install:
	pip install -r requirements.txt

ingest:
	python rag/ingest.py --source ./data/sample_docs

dev:
	uvicorn app.main:app --reload --port 8000

test:
	pytest -q

format:
	black . && isort .

docker-build:
	docker build -t rag-starter:latest .

docker-run:
	docker run -it --rm -p 8000:8000 --env-file .env rag-starter:latest
