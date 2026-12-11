.PHONY: install run test ingest eval frontend

install:
	pip install -e ".[dev]"

run:
	uvicorn app.main:app --reload --port 8000 --app-dir backend

test:
	pytest -q

ingest:
	python scripts/ingest.py

eval:
	python scripts/run_eval.py

frontend:
	cd frontend && npm install && npm run dev
