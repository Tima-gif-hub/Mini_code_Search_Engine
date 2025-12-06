from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

import numpy as np
from numpy.linalg import norm
from sentence_transformers import SentenceTransformer


class EmbeddingIndex:
    def __init__(self, embeddings: np.ndarray, doc_ids: list[int]):
        self.embeddings = embeddings
        self.doc_ids = doc_ids

    @classmethod
    def load(cls, emb_path: Path, mapping_path: Path) -> "EmbeddingIndex":
        embeddings = np.load(emb_path)
        doc_ids = json.loads(mapping_path.read_text())
        return cls(embeddings=embeddings, doc_ids=doc_ids)

    def search(
        self, model: SentenceTransformer, query: str, top_k: int = 20
    ) -> list[tuple[int, float]]:
        if not query.strip():
            return []
        query_emb = model.encode([query], normalize_embeddings=True)
        doc_emb = self.embeddings
        sims = (doc_emb @ query_emb.T).flatten()
        scored = sorted(
            zip(self.doc_ids, sims.tolist()),
            key=lambda pair: pair[1],
            reverse=True,
        )
        return scored[:top_k]


def save_embeddings(
    embeddings: np.ndarray, emb_path: Path, mapping_path: Path, doc_ids: Iterable[int]
) -> None:
    emb_path.parent.mkdir(parents=True, exist_ok=True)
    np.save(emb_path, embeddings)
    mapping_path.write_text(json.dumps(list(doc_ids)))
