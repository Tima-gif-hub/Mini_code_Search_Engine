from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.models import Base
from app.db import engine
from app.routers.search import router as search_router


def create_app() -> FastAPI:
    Base.metadata.create_all(engine)
    app = FastAPI(title="Mini Code Search Engine")
    app.include_router(search_router)
    app.mount("/static", StaticFiles(directory="app/static"), name="static")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    return app


app = create_app()
