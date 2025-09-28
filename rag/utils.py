import os, re, json
from typing import List, Dict
import fitz  # PyMuPDF
import pandas as pd


def read_text_files(root: str) -> List[Dict]:
    items = []
    for dirpath, _, filenames in os.walk(root):
        for fn in filenames:
            p = os.path.join(dirpath, fn)
            doc_id = p.replace('\\', '/')
            
            # Treat job description as special doc_id
            if fn.lower() in ['job_description.txt', 'job_description.pdf', 'jd.txt', 'jd.pdf']:
                if fn.lower().endswith('.pdf'):
                    doc = fitz.open(p)
                    text = ""
                    for page in doc:
                        text += page.get_text()
                else:
                    with open(p, 'r', encoding='utf-8') as f:
                        text = f.read()
                items.append({'doc_id': 'job_description', 'text': text})
            
            # Other text files
            elif fn.lower().endswith(('.md', '.txt', '.rst')):
                with open(p, 'r', encoding='utf-8') as f:
                    items.append({'doc_id': doc_id, 'text': f.read()})
            
            # PDFs
            elif fn.lower().endswith('.pdf'):
                doc = fitz.open(p)
                text = ""
                for page in doc:
                    text += page.get_text()
                items.append({'doc_id': doc_id, 'text': text})
            
            # CSVs
            elif fn.lower().endswith('.csv'):
                df = pd.read_csv(p)
                text = df.to_string(index=False)
                items.append({'doc_id': doc_id, 'text': text})
                
    return items


def chunk_text(text: str, chunk_size: int = 800, overlap: int = 120) -> List[str]:
    tokens = re.findall(r"\S+|\n", text)
    chunks = []
    start = 0
    while start < len(tokens):
        end = min(start + chunk_size, len(tokens))
        chunk = ' '.join(tokens[start:end])
        chunks.append(chunk)
        if end == len(tokens):
            break
        start = max(end - overlap, 0)
    return chunks


def ensure_dirs():
    os.makedirs('storage', exist_ok=True)


def save_ids(ids: List[str], path='storage/ids.json'):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(ids, f, ensure_ascii=False, indent=2)


def load_ids(path='storage/ids.json') -> List[str]:
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_chunks(chunks: Dict[str, str], path='storage/chunks.json'):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(chunks, f, ensure_ascii=False, indent=2)


def load_chunks(path='storage/chunks.json') -> Dict[str, str]:
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)
