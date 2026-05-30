from __future__ import annotations

import json
import uuid
from datetime import datetime

from sqlalchemy import JSON, TIMESTAMP, TEXT, Boolean, Column, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.db.base import Base


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=True)
    full_name = Column(String(255), nullable=True)
    created_at = Column(TIMESTAMP(timezone=True), default=datetime.utcnow)

    designs = relationship("Design", back_populates="owner")
    orders = relationship("Order", back_populates="user")
    favorites = relationship("Favorite", back_populates="user")


class Design(Base):
    __tablename__ = "designs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    title = Column(String(180), nullable=False)
    jewelry_type = Column(String(64), nullable=False)
    prompt = Column(TEXT, nullable=False)
    spec = Column(JSON, nullable=False)
    images = Column(JSON, nullable=False)
    price_total = Column(String(64), nullable=True)
    favorite = Column(Boolean, default=False)
    created_at = Column(TIMESTAMP(timezone=True), default=datetime.utcnow)
    updated_at = Column(TIMESTAMP(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)

    owner = relationship("User", back_populates="designs")
    ai_generations = relationship("AIGeneration", back_populates="design")
    pricing = relationship("Pricing", back_populates="design", uselist=False)
    orders = relationship("Order", back_populates="design")
    favorites = relationship("Favorite", back_populates="design")


class AIGeneration(Base):
    __tablename__ = "ai_generations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    design_id = Column(UUID(as_uuid=True), ForeignKey("designs.id"), nullable=False)
    provider = Column(String(80), nullable=False)
    model = Column(String(128), nullable=True)
    prompt = Column(TEXT, nullable=False)
    output = Column(JSON, nullable=False)
    created_at = Column(TIMESTAMP(timezone=True), default=datetime.utcnow)

    design = relationship("Design", back_populates="ai_generations")


class Order(Base):
    __tablename__ = "orders"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    design_id = Column(UUID(as_uuid=True), ForeignKey("designs.id"), nullable=True)
    status = Column(String(64), nullable=False, default="pending")
    amount = Column(String(64), nullable=False)
    currency = Column(String(8), nullable=False, default="USD")
    metadata_json = Column(JSON, nullable=True)
    created_at = Column(TIMESTAMP(timezone=True), default=datetime.utcnow)

    user = relationship("User", back_populates="orders")
    design = relationship("Design", back_populates="orders")


class Pricing(Base):
    __tablename__ = "pricing"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    design_id = Column(UUID(as_uuid=True), ForeignKey("designs.id"), nullable=False)
    gold_price = Column(String(64), nullable=False)
    diamond_price = Column(String(64), nullable=False)
    making_charge = Column(String(64), nullable=False)
    tax = Column(String(64), nullable=False)
    delivery = Column(String(64), nullable=False)
    total = Column(String(64), nullable=False)
    currency = Column(String(8), nullable=False, default="USD")

    design = relationship("Design", back_populates="pricing")


class Favorite(Base):
    __tablename__ = "favorites"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    design_id = Column(UUID(as_uuid=True), ForeignKey("designs.id"), nullable=False)
    created_at = Column(TIMESTAMP(timezone=True), default=datetime.utcnow)

    user = relationship("User", back_populates="favorites")
    design = relationship("Design", back_populates="favorites")
