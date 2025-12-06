from __future__ import annotations

from typing import Optional

from pydantic import BaseModel


class DocumentOut(BaseModel):
    id: int
    type: str
    title: Optional[str] = None
    description: Optional[str] = None
    language: Optional[str] = None
    file_path: Optional[str] = None
    start_line: Optional[int] = None
    end_line: Optional[int] = None
    tags: Optional[str] = None
    snippet_html: str
    score_bm25: Optional[float] = None
    score_emb: Optional[float] = None
    score_final: float


class SearchResponse(BaseModel):
    results: list[DocumentOut]
