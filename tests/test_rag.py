from rag.pipeline import RAGPipeline

def test_retrieve_basic():
    pipe = RAGPipeline()
    res = pipe.retrieve("What is this project about?", top_k=2)
    
    # Basic checks
    assert isinstance(res, list), "Result should be a list"
    assert len(res) > 0, "Result should not be empty"
    
    # Check keys in first retrieved item
    first = res[0]
    for key in ["chunk_id", "doc_id", "score", "text"]:
        assert key in first, f"Missing key '{key}' in retrieved result"
    
    # Check types
    assert isinstance(first["score"], float), "Score should be a float"
    assert isinstance(first["text"], str) and len(first["text"]) > 0, "Text should be non-empty string"

    print("test_retrieve_basic passed ?")

# Run test manually
if __name__ == "__main__":
    test_retrieve_basic()
