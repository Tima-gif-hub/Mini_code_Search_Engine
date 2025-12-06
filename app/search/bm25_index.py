from __future__ import annotations

import pickle
from pathlib import Path
from typing import Optional

from rank_bm25 import BM25Okapi

from app.search.utils import simple_tokenize


class BM25Index:
    def __init__(self, bm25: BM25Okapi, doc_ids: list[int]):
        self.bm25 = bm25
        self.doc_ids = doc_ids

    @classmethod
    def load(cls, path: Path, doc_ids: list[int]) -> "BM25Index":
        with path.open("rb") as f:
            bm25 = pickle.load(f)
        return cls(bm25=bm25, doc_ids=doc_ids)

    def search(self, query: str, top_k: int = 20) -> list[tuple[int, float]]:
        tokens = simple_tokenize(query)
        if not tokens:
            return []
        scores = self.bm25.get_scores(tokens)
        scored = sorted(
            zip(self.doc_ids, scores),
            key=lambda pair: pair[1],
            reverse=True,
        )
        return scored[:top_k]


def save_bm25(bm25: BM25Okapi, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as f:
        pickle.dump(bm25, f)
