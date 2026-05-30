from __future__ import annotations

import base64
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool

from app.api.deps import get_db
from app.db import crud
from app.db.schemas import (
    ChatRequest,
    ChatResponse,
    GenerateRequest,
    GenerateResponse,
    HistoryResponse,
    PriceBreakdown,
    PriceRequest,
    SaveDesignRequest,
    SaveDesignResponse,
    OrderRequest,
    OrderResponse,
)
from app.services.ai_service import (
    generate_design_studio,
    jewelry_assistant_chat,
)
from app.services.price_service import estimate_design_price
from app.services.pdf_service import export_design_pdf
from app.services.persistence import create_design_record, fetch_user_history

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def ai_chat(request: ChatRequest, db: AsyncSession = Depends(get_db)) -> ChatResponse:
    reply, next_questions = await jewelry_assistant_chat(
        message=request.message,
        history=request.history or [],
        design_spec=request.design_spec,
        provider=request.llm_provider,
    )
    return ChatResponse(
        reply=reply,
        next_questions=next_questions,
        metadata={"provider": request.llm_provider or "ollama"},
    )


@router.post("/generate", response_model=GenerateResponse)
async def ai_generate(request: GenerateRequest, db: AsyncSession = Depends(get_db)) -> GenerateResponse:
    generated = await generate_design_studio(
        prompt=request.prompt,
        jewelry_type=request.jewelry_type,
        options=request.options or {},
        llm_provider=request.llm_provider,
    )
    await create_design_record(
        db=db,
        title=f"{generated.design_spec.style.title()} {generated.design_spec.jewelry_type.title()}",
        prompt=request.prompt,
        jewelry_type=request.jewelry_type,
        spec=generated.design_spec.model_dump(by_alias=True),
        images=[img.model_dump(by_alias=True) for img in generated.images],
        price_total=(generated.price.total if generated.price else generated.metadata.get("price_breakdown", {}).get("total", "")),
    )
    return generated


@router.post("/price", response_model=PriceBreakdown)
async def ai_price(request: PriceRequest) -> PriceBreakdown:
    """Full breakdown including _raw numeric values for frontend animations."""
    return await run_in_threadpool(lambda: estimate_design_price(request.design_spec))


@router.post("/export-pdf")
async def ai_export_pdf(request: SaveDesignRequest) -> dict[str, str]:
    pdf_bytes = await run_in_threadpool(
        lambda: export_design_pdf(
            title=request.title,
            design_spec=request.design_spec,
            images=[img.model_dump() for img in request.images],
            price=request.price.model_dump(),
        )
    )
    return {"pdfBase64": base64.b64encode(pdf_bytes).decode("ascii")}


@router.post("/order", response_model=OrderResponse)
async def ai_order(request: OrderRequest, db: AsyncSession = Depends(get_db)) -> OrderResponse:
    if request.design_id:
        try:
            design_id = UUID(request.design_id)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid design_id")
    elif request.design_spec and request.title and request.prompt and request.jewelry_type and request.images:
        design = await create_design_record(
            db=db,
            title=request.title,
            prompt=request.prompt,
            jewelry_type=request.jewelry_type,
            spec=request.design_spec.model_dump(by_alias=True),
            images=[img.model_dump(by_alias=True) for img in request.images],
            price_total=request.price.total,
        )
        design_id = design.id
    else:
        raise HTTPException(status_code=400, detail="Provide design_id or full design payload.")

    order = await crud.create_order(
        session=db,
        design_id=design_id,
        amount=request.price.total,
        currency=request.price.currency,
        user_id=UUID(request.user_id) if request.user_id else None,
        metadata=request.metadata or {},
    )
    return OrderResponse(order_id=str(order.id), status=order.status, amount=order.amount, currency=order.currency)


@router.post("/save-design", response_model=SaveDesignResponse)
async def ai_save_design(request: SaveDesignRequest, db: AsyncSession = Depends(get_db)) -> SaveDesignResponse:
    design = await create_design_record(
        db=db,
        title=request.title,
        prompt=request.prompt,
        jewelry_type=request.design_spec.jewelry_type,
        spec=request.design_spec.model_dump(by_alias=True),
        images=[img.model_dump(by_alias=True) for img in request.images],
        price_total=request.price.total,
    )
    return SaveDesignResponse(design_id=str(design.id), created_at=design.created_at)


@router.get("/history", response_model=HistoryResponse)
async def ai_history(user_id: UUID | None = None, db: AsyncSession = Depends(get_db)) -> HistoryResponse:
    items = await fetch_user_history(db=db, user_id=user_id)
    return HistoryResponse(designs=[
        {
            "design_id": str(i.id),
            "title": i.title,
            "jewelry_type": i.jewelry_type,
            "prompt": i.prompt,
            "created_at": i.created_at,
            "favorite": i.favorite,
            "total_price": i.price_total,
        }
        for i in items
    ])
