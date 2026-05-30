from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import AIGeneration, Design, Favorite, Order, Pricing, User


async def create_user(session: AsyncSession, email: str | None = None, full_name: str | None = None) -> User:
    user = User(email=email, full_name=full_name)
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


async def get_or_create_user(session: AsyncSession, email: str | None = None) -> User:
    if email:
        result = await session.execute(select(User).where(User.email == email))
        user = result.scalars().first()
        if user:
            return user
    return await create_user(session=session, email=email)


async def save_design(
    session: AsyncSession,
    title: str,
    prompt: str,
    jewelry_type: str,
    spec: dict[str, object],
    images: list[dict[str, object]],
    price_total: str,
    user_id: UUID | None = None,
) -> Design:
    design = Design(
        user_id=user_id,
        title=title,
        prompt=prompt,
        jewelry_type=jewelry_type,
        spec=spec,
        images=images,
        price_total=price_total,
    )
    session.add(design)
    await session.commit()
    await session.refresh(design)
    return design


async def save_pricing(session: AsyncSession, design_id: UUID, pricing: dict[str, object]) -> Pricing:
    model = Pricing(design_id=design_id, **pricing)
    session.add(model)
    await session.commit()
    await session.refresh(model)
    return model


async def save_ai_generation(
    session: AsyncSession,
    design_id: UUID,
    provider: str,
    model: str | None,
    prompt: str,
    output: dict[str, object],
) -> AIGeneration:
    record = AIGeneration(
        design_id=design_id,
        provider=provider,
        model=model,
        prompt=prompt,
        output=output,
    )
    session.add(record)
    await session.commit()
    await session.refresh(record)
    return record


async def fetch_history(session: AsyncSession, user_id: UUID | None = None) -> list[Design]:
    query = select(Design).order_by(Design.created_at.desc())
    if user_id:
        query = query.where(Design.user_id == user_id)
    result = await session.execute(query)
    return result.scalars().all()


async def create_order(
    session: AsyncSession,
    design_id: UUID,
    amount: str,
    currency: str,
    user_id: UUID | None = None,
    metadata: dict[str, object] | None = None,
) -> Order:
    order = Order(
        design_id=design_id,
        user_id=user_id,
        amount=amount,
        currency=currency,
        metadata_json=metadata,
    )
    session.add(order)
    await session.commit()
    await session.refresh(order)
    return order


async def toggle_favorite(session: AsyncSession, design_id: UUID, user_id: UUID) -> Favorite:
    favorite = Favorite(design_id=design_id, user_id=user_id)
    session.add(favorite)
    await session.commit()
    await session.refresh(favorite)
    return favorite
