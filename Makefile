VENV?=venv
PYTHON?=python

install:
	$(PYTHON) -m venv $(VENV)
	. $(VENV)/bin/activate && pip install -U pip && pip install -r requirements.txt

run:
	. $(VENV)/bin/activate && uvicorn app.main:app --reload

index:
	. $(VENV)/bin/activate && $(PYTHON) scripts/index_data.py

test:
	. $(VENV)/bin/activate && pytest -q

docker-build:
	docker compose build

docker-up:
	docker compose up
