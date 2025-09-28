import os, faiss
from dotenv import load_dotenv
from typing import List, Dict
from sentence_transformers import SentenceTransformer
from rag.utils import load_ids, load_chunks
from rag.prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE


class RAGPipeline:
    def __init__(self):
        load_dotenv()
        self.top_k = int(os.getenv('TOP_K', '4'))

        # Embedding model
        emb_model_name = os.getenv('EMBEDDING_MODEL', 'sentence-transformers/all-MiniLM-L6-v2')
        self.emb_model = SentenceTransformer(emb_model_name)

        # Load FAISS index + IDs + chunks
        self.index = faiss.read_index('storage/index.faiss')
        self.ids = load_ids('storage/ids.json')
        self.chunks = load_chunks('storage/chunks.json')  # chunk_id -> text

    def _embed(self, texts: List[str]):
        """Return normalized embeddings for query or text list."""
        return self.emb_model.encode(texts, normalize_embeddings=True, convert_to_numpy=True)

    def retrieve(self, query: str, top_k: int = None) -> List[Dict]:
        """Return top_k most relevant chunks for a query."""
        top_k = top_k or self.top_k
        q = self._embed([query]).astype('float32')
        D, I = self.index.search(q, top_k)
        results = []
        for score, idx in zip(D[0].tolist(), I[0].tolist()):
            if idx == -1:
                continue
            cid = self.ids[idx]
            doc_id = cid.split('#chunk')[0]
            text = self.chunks.get(cid, "")
            results.append({
                'doc_id': doc_id,
                'chunk_id': cid,
                'score': float(score),
                'text': text
            })
        return results

    def build_prompt(self, question: str, contexts: List[Dict]) -> str:
        """Build structured prompt using USER_PROMPT_TEMPLATE with job description."""
        # 1. Candidate chunks from retrieval
        candidate_chunks = [
            f"{c['text']} (source: {c['doc_id']})"
            for c in contexts if c['doc_id'] != "job_description"
        ]
        candidate_context = "\n\n".join(candidate_chunks)
    
        # 2. Load job description from all chunks (always include it)
        job_desc_chunks = [self.chunks[cid] for cid in self.chunks if cid.startswith("job_description")]
        job_desc = "\n\n".join(job_desc_chunks) if job_desc_chunks else "Job description not found."
    
        return USER_PROMPT_TEMPLATE.format(
            job_description=job_desc,
            context=candidate_context,
            question=question
        )


    def generate(self, question: str, contexts: List[Dict]) -> str:
        """Generate answer using Gemini or local fallback."""
        prompt = self.build_prompt(question, contexts)

        if os.getenv("GEMINI_API_KEY"):
            try:
                import google.generativeai as genai
                genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
                model_name = os.getenv("MODEL_NAME", "gemini-2.5-flash-lite")
                model = genai.GenerativeModel(model_name)
                resp = model.generate_content(prompt)
                return resp.text
            except Exception as e:
                return f"[Gemini error: {e}]"

        # Local fallback
        return f"(Local RAG Fallback)\n\nBased on retrieved info:\n{prompt}"

    def ask(self, question: str) -> Dict:
        """Retrieve relevant chunks and generate an answer."""
        retrieved = self.retrieve(question, self.top_k)
        answer = self.generate(question, retrieved)
        return {"answer": answer, "contexts": retrieved}
