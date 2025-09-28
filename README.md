# AAIDC 2025 — AI Hiring Assistant RAG (readytensor_rag_starter)

A production-ready Retrieval-Augmented Generation (RAG) starter built for evaluating job candidates via resumes and job descriptions. Integrates embeddings, FAISS, and LLMs for semantic search and candidate ranking.

---

## Features

* FastAPI API with `/ingest`, `/ingest_resumes`, and `/ask` routes
* Pluggable embeddings (local `sentence-transformers` or Gemini embeddings)
* FAISS vector store persisted to disk
* Transparent RAG pipeline (chunk → embed → index → retrieve → generate)
* Configurable via `.env`
* Bulk ingestion of resumes and job descriptions
* Swagger UI `/docs` and ReDoc `/redoc` support

---

## Quickstart

### 1) Clone & create environment

```bash
git clone <your-repo-url>
cd readytensor_rag_starter
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2) Configure environment

Copy `.env.example` to `.env` and set values:

```bash
cp .env.example .env
```

**Key variables:**

* `EMBEDDING_PROVIDER` — "local" or "gemini"
* `LLM_PROVIDER` — "gemini" (or local/testing)
* `EMBEDDING_MODEL` — e.g., `sentence-transformers/all-MiniLM-L6-v2`
* `MODEL_NAME` — e.g., `gemini-2.5-flash-lite`
* `GEMINI_API_KEY` — if using Gemini
* `CHUNK_SIZE`, `CHUNK_OVERLAP`, `TOP_K`, `MAX_TOKENS`, `TEMPERATURE`

### 3) Ingest resumes and job descriptions

**Bulk ingestion:**

```bash
python -m rag.ingest --source data/resumes_and_jd
```

**Single file ingestion:**

```bash
curl -X POST "http://localhost:8000/ingest" \
-H "Content-Type: application/json" \
-d '{"file_path":"data/resumes_and_jd/jake.pdf"}'
```

This will build/persist the FAISS index and metadata for semantic search.

### 4) Run the API

```bash
uvicorn app.main:app --reload
```

**Swagger UI:** [http://localhost:8000/docs](http://localhost:8000/docs)
**ReDoc:** [http://localhost:8000/redoc](http://localhost:8000/redoc)

### 5) Ask a question

```bash
curl -X POST "http://localhost:8000/ask" \
-H "Content-Type: application/json" \
-d '{"question":"Rank candidates for the MetaHuman Specialist role","top_k":4}'
```

---

## Project Structure

```
readytensor_rag_starter/
├── app/
│   └── main.py                     # FastAPI app
├── rag/
│   ├── ingest.py                   # Resume/job ingestion
│   ├── pipeline.py                 # RAG pipeline logic
│   ├── prompt.py                   # Prompts for candidate evaluation
│   └── utils.py                    # Helpers (PDF parsing, embeddings, vector store)
├── data/
│   └── resumes_and_jd/             # PDFs, job descriptions, candidates.csv
├── storage/                        # generated FAISS index + metadata (runtime)
├── .env_example
├── .gitignore
├── requirements.txt
└── README.md
```

---

## API Endpoints

| Method | Endpoint        | Description                               |
| ------ | --------------- | ----------------------------------------- |
| POST   | /ask            | Ask a query or rank candidates            |
| POST   | /ingest         | Ingest a single resume or job description |
| POST   | /ingest_resumes | Bulk ingest all resumes                   |

---

## Usage Tips

* Place all resumes and job descriptions in `data/resumes_and_jd/`
* Run `python -m rag.ingest --source data/resumes_and_jd` before querying
* Start the API server with `uvicorn app.main:app --reload`
* Query `/ask` to evaluate or rank candidates

---

## Requirements

* fastapi
* uvicorn[standard]
* python-multipart
* pydantic
* openai
* langchain
* tiktoken
* pandas
* numpy
* python-docx
* PyPDF2
* sentence-transformers
* faiss-cpu

---

## Make Targets

```bash
make install       # pip install -r requirements.txt
make ingest        # bulk ingest resumes/job descriptions
make dev           # start uvicorn server
make test          # run tests
make format        # black + isort formatting
```

---

## Security & Reproducibility

* Keep secrets in `.env` (never commit). `.env_example` provided.
* FAISS indexes are deterministic given the same inputs.
* Pin dependency versions in `requirements.txt` for reproducibility.

---

## License

MIT License
