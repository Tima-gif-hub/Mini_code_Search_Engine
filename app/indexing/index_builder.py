from __future__ import annotations

import json
from pathlib import Path
from typing import List

from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer

from app.config import settings
from app.db import engine, get_session
from app.indexing.loader import load_code_snippets, load_tasks
from app.models import Base, Document
from app.search.bm25_index import save_bm25
from app.search.embeddings_index import save_embeddings
from app.search.utils import simple_tokenize


def _doc_to_text(doc: Document) -> str:
    parts = [
        doc.title or "",
        doc.description or "",
        doc.content or "",
        doc.tags or "",
    ]
    return "\n".join(parts)


def build_indexes(data_dir: Path | None = None) -> None:
    Base.metadata.create_all(engine)
    data_dir = data_dir or Path(settings.index_data_dir)
    tasks_path = data_dir / "tasks.json"
    code_dir = data_dir / "code"

    raw_docs: List[dict] = []
    raw_docs.extend(load_tasks(tasks_path))
    raw_docs.extend(load_code_snippets(code_dir))

    with get_session() as session:
        session.query(Document).delete()
        session.flush()
        docs: List[Document] = []
        for doc in raw_docs:
            docs.append(Document(**doc))
        session.add_all(docs)
        session.commit()

        doc_ids = [doc.id for doc in session.query(Document).all()]
        text_corpus = []
        ordered_docs = session.query(Document).order_by(Document.id).all()
        for doc in ordered_docs:
            text_corpus.append(_doc_to_text(doc))

    tokenized_corpus = [simple_tokenize(text) for text in text_corpus]
    bm25 = BM25Okapi(tokenized_corpus)
    index_dir = Path(settings.index_data_dir) / "index"
    doc_ids_path = index_dir / "doc_ids.json"
    save_bm25(bm25, index_dir / "bm25.pkl")
    doc_ids_path.write_text(json.dumps([doc.id for doc in ordered_docs]))

    model = SentenceTransformer(settings.embedding_model_name)
    embeddings = model.encode(text_corpus, normalize_embeddings=True)
    save_embeddings(embeddings, index_dir / "embeddings.npy", doc_ids_path, [d.id for d in ordered_docs])


if __name__ == "__main__":
    build_indexes()
