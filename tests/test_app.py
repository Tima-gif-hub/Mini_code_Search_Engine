import os
from pathlib import Path

os.environ.setdefault("DATABASE_URL", "sqlite:///./test.db")
os.environ.setdefault("INDEX_DATA_DIR", "./data")

from fastapi.testclient import TestClient  # noqa: E402

from app.indexing.index_builder import build_indexes  # noqa: E402
from app.main import app  # noqa: E402


def setup_module(module=None):
    build_indexes(Path(os.environ["INDEX_DATA_DIR"]))


client = TestClient(app)


def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_search_returns_results():
    resp = client.get("/search", params={"q": "fibonacci", "mode": "bm25", "top_k": 5})
    assert resp.status_code == 200
    data = resp.json()
    assert "results" in data
    assert len(data["results"]) >= 1
