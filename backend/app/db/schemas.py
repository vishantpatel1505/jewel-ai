from __future__ import annotations

from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class DesignSpec(BaseModel):
    jewelry_type: str
    metal: str
    stone: str
    style: str
    budget: Optional[str] = None
    estimated_weight: Optional[str] = None
    ring_size: Optional[str] = None
    carat: Optional[float] = None
    band_style: Optional[str] = None
    polish: Optional[str] = None
    engraving: Optional[str] = None
    occasion: Optional[str] = None
    free_text: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class ChatRequest(BaseModel):
    message: str
    history: Optional[List[dict[str, str]]] = None
    design_spec: Optional[DesignSpec] = None
    llm_provider: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class ChatResponse(BaseModel):
    reply: str
    next_questions: List[str] = []
    metadata: dict[str, Any] = {}

    model_config = ConfigDict(from_attributes=True)


class GenerateRequest(BaseModel):
    prompt: str
    jewelry_type: str
    options: Optional[dict[str, Any]] = None
    llm_provider: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class ImageVariant(BaseModel):
    id: str
    title: str
    url: str
    type: str
    metadata: Optional[dict[str, Any]] = None

    model_config = ConfigDict(from_attributes=True)


class GenerateResponse(BaseModel):
    design_spec: DesignSpec
    images: List[ImageVariant]
    prompt: str
    metadata: dict[str, Any]
    price: PriceBreakdown | None = None

    model_config = ConfigDict(from_attributes=True)


class PriceRequest(BaseModel):
    design_spec: DesignSpec

    model_config = ConfigDict(from_attributes=True)


class PriceBreakdown(BaseModel):
    gold_price: str
    diamond_price: str
    making_charge: str
    customization_fee: str = "$0.00"
    certification: str = "$0.00"
    tax: str
    delivery: str
    total: str
    currency: str = "USD"
    _raw: Optional[dict[str, float]] = None

    model_config = ConfigDict(from_attributes=True)


class SaveDesignRequest(BaseModel):
    user_id: Optional[str] = None
    title: str
    design_spec: DesignSpec
    images: List[ImageVariant]
    price: PriceBreakdown
    prompt: str

    model_config = ConfigDict(from_attributes=True)


class SaveDesignResponse(BaseModel):
    design_id: str
    created_at: datetime
    success: bool = True

    model_config = ConfigDict(from_attributes=True)


class HistoryResponseItem(BaseModel):
    design_id: str
    title: str
    jewelry_type: str
    prompt: str
    created_at: datetime
    favorite: bool
    total_price: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class HistoryResponse(BaseModel):
    designs: List[HistoryResponseItem]

    model_config = ConfigDict(from_attributes=True)


class OrderRequest(BaseModel):
    design_id: Optional[str] = None
    title: Optional[str] = None
    prompt: Optional[str] = None
    jewelry_type: Optional[str] = None
    design_spec: Optional[DesignSpec] = None
    images: Optional[List[ImageVariant]] = None
    price: PriceBreakdown
    user_id: Optional[str] = None
    metadata: Optional[dict[str, Any]] = None

    model_config = ConfigDict(from_attributes=True)


class OrderResponse(BaseModel):
    order_id: str
    status: str
    amount: str
    currency: str
    success: bool = True

    model_config = ConfigDict(from_attributes=True)
