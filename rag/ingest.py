import os
import json
import numpy as np
import faiss
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from .utils import read_text_files, chunk_text, ensure_dirs, save_ids, save_chunks

def main_custom(source_folder: str):
    """
    Ingest all documents in the folder:
    - PDFs: candidate resumes
    - CSV: applicant metadata
    - TXT/MD/PDF: job description (treated separately)
    """
    load_dotenv()
    emb_model_name = os.getenv('EMBEDDING_MODEL', 'sentence-transformers/all-MiniLM-L6-v2')

    if not os.path.isdir(source_folder):
        raise FileNotFoundError(f"Source folder not found: {source_folder}")

    # Read all files
    docs = read_text_files(source_folder)

    # Get chunk settings from env
    chunk_size = int(os.getenv('CHUNK_SIZE', '800'))
    overlap = int(os.getenv('CHUNK_OVERLAP', '120'))

    texts, ids, chunks_dict = [], [], {}

    for d in docs:
        # Assign special doc_id for job description
        doc_id = d['doc_id']
        if doc_id.lower().endswith(('job_description.txt', 'job_description.pdf', 'jd.txt', 'jd.pdf')):
            doc_id = 'job_description'
        
        parts = chunk_text(d['text'], chunk_size=chunk_size, overlap=overlap)
        for i, ch in enumerate(parts):
            cid = f"{doc_id}#chunk{i}"
            texts.append(ch)
            ids.append(cid)
            chunks_dict[cid] = ch

    if not texts:
        print("No documents found for ingestion.")
        return

    # Generate embeddings
    model = SentenceTransformer(emb_model_name)
    embs = model.encode(texts, normalize_embeddings=True, convert_to_numpy=True)

    # Normalize embeddings
    norms = np.linalg.norm(embs, axis=1, keepdims=True) + 1e-12
    embs = embs / norms

    # Build FAISS index
    dim = embs.shape[1]
    index = faiss.IndexFlatIP(dim)
    index.add(embs.astype('float32'))

    # Save index + ids + chunks
    ensure_dirs()
    faiss.write_index(index, 'storage/index.faiss')
    save_ids(ids, 'storage/ids.json')
    save_chunks(chunks_dict, 'storage/chunks.json')

    print(f"Ingested {len(texts)} chunks from {len(docs)} files. Index + chunks saved to storage.")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', type=str, required=True,
                        help="Folder containing PDFs, CSV, and job description files (txt/pdf)")
    args = parser.parse_args()
    main_custom(args.source)
