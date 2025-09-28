from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from rag.pipeline import RAGPipeline
import os

# Import the new ingest function
from rag.ingest import main_custom

# ---------------- FastAPI App ----------------
app = FastAPI(title="AAIDC 2025 RAG Starter", version="1.1.0")

# ---------------- Enable CORS ----------------
origins = [
    "http://localhost:3000",  # Frontend origin
    "http://127.0.0.1:3000",
    "*",  # Optional: allow all origins for dev
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

pipeline = None

# ---------------- Schemas ----------------
class AskRequest(BaseModel):
    query: str
    top_k: int | None = None

# ---------------- Startup ----------------
@app.on_event("startup")
def startup_event():
    global pipeline
    try:
        pipeline = RAGPipeline()
        print("Pipeline initialized successfully")
    except Exception as e:
        pipeline = None
        print("Pipeline not initialized yet:", e)

# ---------------- Ask Endpoint ----------------
@app.post("/ask")
def ask(req: AskRequest):
    global pipeline
    if pipeline is None:
        pipeline = RAGPipeline()
    res = pipeline.ask(req.query) if req.top_k is None else {
        **pipeline.ask(req.query),
        "top_k": req.top_k,
    }
    return res

# ---------------- Old Ingest ----------------
@app.post("/ingest")
def ingest(source: str = "data/sample_docs"):
    main_custom(source)
    global pipeline
    pipeline = RAGPipeline()
    return {"status": "ok", "source": source}

# ---------------- New Ingest for Resumes + JDs ----------------
@app.post("/ingest_resumes")
def ingest_resumes(source_folder: str = "data/resumes_and_jd"):
    """
    Ingest all resumes + job descriptions in the given folder.
    """
    main_custom(source_folder)
    global pipeline
    pipeline = RAGPipeline()
    return {"status": "ok", "source_folder": source_folder}
