import json
import argparse
from typing import List
from rag.pipeline import RAGPipeline

def precision_at_k(retrieved_ids: List[str], relevant_ids: List[str], k: int) -> float:
    """
    Compute precision@k for retrieval.
    retrieved_ids: list of retrieved doc_ids (or chunk_ids).
    relevant_ids: list of ground-truth doc_ids (or chunk_ids).
    """
    topk = retrieved_ids[:k]
    hits = sum(1 for id_ in topk if id_ in relevant_ids)
    return hits / max(k, 1)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--qa", type=str, default="./data/qa_small.json", help="Path to QA pairs JSON")
    parser.add_argument("--k", type=int, default=4, help="Number of docs to retrieve for evaluation")
    args = parser.parse_args()

    pipe = RAGPipeline()

    try:
        with open(args.qa, "r", encoding="utf-8") as f:
            examples = json.load(f)
    except FileNotFoundError:
        examples = [
            {
                "q": "What is this project about?",
                "relevant_ids": ["data/sample_docs/intro.md#chunk0"]  # use chunk ids for granularity
            },
        ]

    precs = []
    for ex in examples:
        res = pipe.retrieve(ex["q"], top_k=args.k)
        retrieved_ids = [r["chunk_id"] for r in res]  # use chunk_id instead of doc_id
        p = precision_at_k(retrieved_ids, ex.get("relevant_ids", []), args.k)
        precs.append(p)

    if precs:
        print(f"precision@{args.k}: {sum(precs)/len(precs):.3f}")
    else:
        print("No examples evaluated.")

if __name__ == "__main__":
    main()
