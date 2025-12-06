from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

from sentence_transformers import SentenceTransformer
from sqlalchemy import select

from app.config import settings
from app.db import get_session
from app.models import Document
from app.search.bm25_index import BM25Index
from app.search.embeddings_index import EmbeddingIndex
from app.search.highlighter import render_code_snippet, render_text
from app.search.utils import simple_tokenize


class SearchService:
    def __init__(self) -> None:
        index_dir = Path(settings.index_data_dir) / "index"
        self.index_dir = index_dir
        self.bm25_path = index_dir / "bm25.pkl"
        self.emb_path = index_dir / "embeddings.npy"
        self.doc_ids_path = index_dir / "doc_ids.json"
        self.model_name = settings.embedding_model_name

        self.bm25_index: Optional[BM25Index] = None
        self.emb_index: Optional[EmbeddingIndex] = None
        self.model: Optional[SentenceTransformer] = None

    def load_indexes(self) -> None:
        if self.bm25_index and self.emb_index and self.model:
            return
        if not self.doc_ids_path.exists():
            raise RuntimeError("Index not found. Run scripts/index_data.py first.")
        doc_ids = json.loads(self.doc_ids_path.read_text())
        if self.bm25_path.exists():
            self.bm25_index = BM25Index.load(self.bm25_path, doc_ids)
        if self.emb_path.exists():
            self.emb_index = EmbeddingIndex.load(self.emb_path, self.doc_ids_path)
        self.model = SentenceTransformer(self.model_name)

    def search(
        self,
        query: str,
        top_k: int = 20,
        mode: str = "combined",
        arg_name: Optional[str] = None,
        has_loop: Optional[bool] = None,
    ):
        if not query.strip():
            return []
        self.load_indexes()
        terms = simple_tokenize(query)
        bm25_res: List[Tuple[int, float]] = []
        emb_res: List[Tuple[int, float]] = []

        if mode in ("bm25", "combined") and self.bm25_index:
            bm25_res = self.bm25_index.search(query, top_k=top_k * 2)
        if mode in ("emb", "combined") and self.emb_index and self.model:
            emb_res = self.emb_index.search(self.model, query, top_k=top_k * 2)

        if mode == "bm25":
            combined = bm25_res
        elif mode == "emb":
            combined = emb_res
        else:
            combined = self._combine_scores(bm25_res, emb_res, alpha=settings.alpha_bm25)

        doc_map = self._fetch_documents([doc_id for doc_id, _ in combined])
        filtered = []
        for doc_id, score in combined:
            doc = doc_map.get(doc_id)
            if not doc:
                continue
            if arg_name and not self._matches_arg(doc, arg_name):
                continue
            if has_loop is not None and not self._matches_loop(doc, has_loop):
                continue
            filtered.append((doc, score, self._get_scores(doc_id, bm25_res, emb_res, mode)))
            if len(filtered) >= top_k:
                break
        results = [
            self._serialize_document(doc, score_tuple, terms)
            for doc, _, score_tuple in filtered
        ]
        return results

    def _combine_scores(
        self, bm25_res: List[Tuple[int, float]], emb_res: List[Tuple[int, float]], alpha: float
    ) -> List[Tuple[int, float]]:
        bm25_norm = self._normalize_scores(bm25_res)
        emb_norm = self._normalize_scores(emb_res)
        all_ids = set(bm25_norm) | set(emb_norm)
        combined = []
        for doc_id in all_ids:
            bm = bm25_norm.get(doc_id, 0.0)
            em = emb_norm.get(doc_id, 0.0)
            combined.append((doc_id, alpha * bm + (1 - alpha) * em))
        combined.sort(key=lambda x: x[1], reverse=True)
        return combined

    def _normalize_scores(self, scores: List[Tuple[int, float]]) -> Dict[int, float]:
        if not scores:
            return {}
        values = [s for _, s in scores]
        max_s, min_s = max(values), min(values)
        if max_s == min_s:
            return {doc_id: 1.0 for doc_id, _ in scores}
        return {doc_id: (score - min_s) / (max_s - min_s) for doc_id, score in scores}

    def _fetch_documents(self, doc_ids: Iterable[int]) -> Dict[int, Document]:
        with get_session() as session:
            stmt = select(Document).where(Document.id.in_(list(doc_ids)))
            docs = session.scalars(stmt).all()
            return {doc.id: doc for doc in docs}

    def _get_scores(
        self,
        doc_id: int,
        bm25_res: List[Tuple[int, float]],
        emb_res: List[Tuple[int, float]],
        mode: str,
    ) -> tuple[Optional[float], Optional[float], float]:
        bm25_score = next((s for i, s in bm25_res if i == doc_id), None)
        emb_score = next((s for i, s in emb_res if i == doc_id), None)
        final_score = (
            bm25_score if mode == "bm25" else emb_score if mode == "emb" else None
        )
        if final_score is None:
            bm_norm = self._normalize_scores(bm25_res)
            emb_norm = self._normalize_scores(emb_res)
            final_score = settings.alpha_bm25 * bm_norm.get(doc_id, 0.0) + (
                1 - settings.alpha_bm25
            ) * emb_norm.get(doc_id, 0.0)
        return bm25_score, emb_score, final_score

    def _serialize_document(
        self,
        doc: Document,
        scores: tuple[Optional[float], Optional[float], float],
        terms: Iterable[str],
    ) -> dict:
        bm25_score, emb_score, final_score = scores
        snippet = (
            render_code_snippet(doc.content, doc.language, terms)
            if doc.type == "code"
            else render_text(doc.description or doc.content, terms)
        )
        return {
            "id": doc.id,
            "type": doc.type,
            "title": doc.title,
            "description": doc.description,
            "language": doc.language,
            "file_path": doc.file_path,
            "start_line": doc.start_line,
            "end_line": doc.end_line,
            "tags": doc.tags,
            "snippet_html": snippet,
            "score_bm25": bm25_score,
            "score_emb": emb_score,
            "score_final": final_score,
        }

    def _matches_arg(self, doc: Document, arg_name: str) -> bool:
        meta = doc.extra_metadata or {}
        arg_names = meta.get("arg_names", [])
        return arg_name in arg_names

    def _matches_loop(self, doc: Document, has_loop: bool) -> bool:
        meta = doc.extra_metadata or {}
        return bool(meta.get("has_loop")) == bool(has_loop)


search_service = SearchService()
