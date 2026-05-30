from __future__ import annotations

from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import crud


async def create_design_record(
    db: AsyncSession,
    title: str,
    prompt: str,
    jewelry_type: str,
    spec: dict[str, object],
    images: list[dict[str, object]],
    price_total: str,
    user_id: UUID | None = None,
):
    return await crud.save_design(
        session=db,
        title=title,
        prompt=prompt,
        jewelry_type=jewelry_type,
        spec=spec,
        images=images,
        price_total=price_total,
        user_id=user_id,
    )


async def fetch_user_history(db: AsyncSession, user_id: UUID | None = None):
    return await crud.fetch_history(session=db, user_id=user_id)
