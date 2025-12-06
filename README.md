# Mini Code Search Engine

A small but fully fledged search engine for code snippets and programming tasks. It ingests local source files and task definitions into PostgreSQL, builds both a **BM25 inverted index** and a **vector index over sentence embeddings**, and serves them via a **FastAPI** web UI and JSON API. Results include syntax-highlighted snippets, metadata (language, path, line numbers), and optional Python structural filters.

This project is a compact example of **Information Retrieval for code** (IR + embeddings) with clean architecture, reproducible setup (Docker, virtualenv), and clear separation of storage, indexing, and query serving.

---

## Key features
- **Hybrid search**: BM25 over titles/descriptions/tags/code; semantic search via `sentence-transformers`; configurable combined scoring.
- **Code & task corpus**: demo code in `data/code/` (multiple languages) plus task documents from `data/tasks.json`.
- **Rich metadata**: type (`code`/`task`), language, file path, line ranges for snippets.
- **Developer-friendly UI**: FastAPI templates, search-mode selector (`bm25`, `emb`, `combined`), Pygments syntax highlighting and `<mark>` term highlighting.
- **Python AST filters (demo)**: filter by argument name or presence of loops (`has_loop`).
- **Production-style setup**: PostgreSQL + SQLAlchemy, Docker Compose stack (`app` + `db`), virtualenv workflow, basic pytest smoke tests.

---

## Tech stack
- Python 3.10+
- FastAPI, Uvicorn
- SQLAlchemy, PostgreSQL
- `rank-bm25`
- `sentence-transformers` (e.g., `all-MiniLM-L6-v2`)
- `python-dotenv`
- Jinja2, Pygments
- pytest
- Docker, Docker Compose

---

## Architecture overview
1) **Storage (PostgreSQL)**: `documents` table holds normalized items (code snippets and tasks) with metadata and text.  
2) **Indexing (`scripts/index_data.py`)**: walks `data/`, splits source files into snippets (language, path, line ranges), loads tasks, writes `Document` rows, builds BM25 corpus and embedding matrix (`.npy`) + ID→index mapping.  
3) **Search (`app/search/`)**: BM25 ranking, embedding cosine similarity, combined scoring with normalization, simple text/code highlighter.  
4) **API & UI (`app/main.py`, `app/routers/search.py`)**: `GET /health`, `GET /search` (modes + filters), `GET /` HTML UI with the same backend, Pygments-rendered snippets.  
5) **Infrastructure (`Dockerfile`, `docker-compose.yml`)**: `db` (PostgreSQL + volume), `app` (FastAPI configured via `.env`).  

---

## Prerequisites
- Python 3.10+
- PostgreSQL (or use Docker Compose)
- Docker & Docker Compose (optional but recommended)

---

## Setup (local development)
1) Create and activate a virtual environment:
```bash
python -m venv venv
# Linux/macOS
source venv/bin/activate
# Windows (PowerShell)
venv\Scripts\Activate.ps1
```
2) Install dependencies (venv must be active):
```bash
pip install -r requirements.txt
```
3) Configure env vars: copy `.env.example` to `.env` and set PostgreSQL values. The app prefers `DATABASE_URL` (e.g., `postgresql+psycopg2://user:password@host:5432/code_search`); if missing, it builds one from `POSTGRES_*`.

### Database & indexing
- Ensure PostgreSQL is running and credentials in `.env` are correct.
- Populate data and build BM25/embedding artifacts:
```bash
python scripts/index_data.py
```
This ingests demo data from `data/` (code snippets + `tasks.json`), writes rows into PostgreSQL, and saves indices under `data/index/`. Re-run after changing data to refresh indexes.

### Run the app (local)
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
Then:
- UI: http://localhost:8000  
- Health: `GET /health`  
- JSON search: `GET /search?q=...`  

---

## Docker / Docker Compose
1) Copy `.env.example` to `.env` (compose reads it).  
2) Build and start:
```bash
docker compose build
docker compose up
```
3) After `db` is up, run the indexer inside the app container:
```bash
docker compose exec app python scripts/index_data.py
```
The app listens on http://localhost:8000 and talks to PostgreSQL at `db:5432` inside the Docker network.

For development you can:
- run PostgreSQL via Docker and the app locally in a virtualenv, or
- run the full stack in Docker as above.

---

## Project structure
- `app/main.py` – FastAPI entrypoint, mounts routes/static.
- `app/config.py` – environment config.
- `app/db.py` – SQLAlchemy engine/session.
- `app/models.py` – SQLAlchemy models (`Document`).
- `app/indexing/` – loaders and index builder.
- `app/search/` – BM25, embeddings, combined search, highlighting.
- `app/routers/search.py` – API + HTML routes.
- `app/templates/`, `app/static/` – UI assets.
- `data/` – demo code/task data and generated indexes.
- `scripts/index_data.py` – CLI to rebuild indexes.
- `tests/` – basic pytest suite.

---

## Testing
With the virtual environment active:
```bash
pytest
```
Tests set `DATABASE_URL` to an in-repo SQLite DB for isolation; production remains PostgreSQL-first.

---

## Example queries
- UI: search for `fibonacci`, `hashmap`, or `reverse list`; switch modes (BM25, Embeddings, Combined); try Python filters (argument name, loop presence).
- API:
```http
GET /search?q=fibonacci&mode=bm25
GET /search?q=hashmap&mode=combined&top_k=20
GET /search?q=binary+search&mode=combined
```

---

## Possible extensions
- Index real Git repositories with per-repo metadata.
- Add richer structural filters (decorators, return types, etc.).
- Support incremental/background indexing for large codebases.
- Provide CLI/editor integrations that call the `/search` API.

Even in its current form, the project demonstrates a complete pipeline for hybrid code search, from raw files to a usable web interface backed by PostgreSQL and containerized infrastructure.
