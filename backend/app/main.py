"""FastAPI backend for the JewelAI Studio AI jewelry platform."""

from __future__ import annotations

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.ai import router as ai_router
from app.core.config import settings
from app.core.logger import create_logger
from app.db.base import Base
from app.db.session import engine
from app.lib.config import ai_config_summary

logger = create_logger(__name__)

app = FastAPI(
    title=settings.app_name,
    description="JewelAI Studio backend with premium AI jewelry orchestration.",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(ai_router, prefix=f"{settings.api_prefix}/ai", tags=["ai"])


@app.on_event("startup")
async def on_startup() -> None:
    logger.info("Starting JewelAI Studio backend...")
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Database tables verified.")
    except Exception as exc:
        logger.warning("Database startup skipped: %s", exc)


@app.get("/health")
def health() -> JSONResponse:
    summary = ai_config_summary()
    return JSONResponse(
        {
            "app": settings.app_name,
            "version": "1.0.0",
            "database": settings.database_url,
            **summary,
        }
    )


def start() -> None:
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=settings.port,
        reload=settings.debug,
        log_level="info",
    )


if __name__ == "__main__":
    start()
