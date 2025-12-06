from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.schemas import SearchResponse
from app.search.combined_search import search_service


templates = Jinja2Templates(directory="app/templates")
router = APIRouter()


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}


@router.get("/search", response_model=SearchResponse)
def search(
    q: str = Query(..., description="Search query"),
    top_k: int = Query(20, ge=1, le=100),
    mode: str = Query("combined", pattern="^(bm25|emb|combined)$"),
    arg_name: Optional[str] = Query(None, description="Python argument name filter"),
    has_loop: Optional[bool] = Query(None, description="Python loop filter"),
):
    try:
        results = search_service.search(
            query=q, top_k=top_k, mode=mode, arg_name=arg_name, has_loop=has_loop
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"results": results}


@router.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {"request": request},
    )
