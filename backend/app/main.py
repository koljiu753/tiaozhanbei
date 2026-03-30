from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.routes import api_router
from app.core.config import settings
from app.core.logging import setup_logging
from app.db.base import Base
from app.db.session import engine


def create_app() -> FastAPI:
    setup_logging()
    logging.getLogger(__name__).info("Starting app: %s", settings.app_name)

    app = FastAPI(title=settings.app_name)

    if settings.cors_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=settings.cors_origins,
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    app.include_router(api_router, prefix=settings.api_v1_prefix)

    # 原型阶段：尝试自动建表（若 MySQL 不可用也不阻塞启动）
    @app.on_event("startup")
    async def _startup() -> None:
        try:
            Base.metadata.create_all(bind=engine)
        except Exception as e:
            logging.getLogger(__name__).warning("Auto create tables skipped: %s", e)

    return app


app = create_app()

