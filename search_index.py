from elasticsearch import Elasticsearch
from sentence_transformers import SentenceTransformer
import numpy as np

# ENVIRONMENT CONFIGURATION
HOST = "localhost"
PORT = 9200
SCHEME = "http"
INDEX_NAME = "test-lab"
EMBED_MODEL_NAME = "all-MiniLM-L6-v2"

def create_client():
    nodes = [{"host": HOST, "port": PORT, "scheme": SCHEME}]
    return Elasticsearch(nodes)

es = create_client()
model = SentenceTransformer(EMBED_MODEL_NAME)

def embed(text: str) -> list[float]:
    vec = model.encode(text, normalize_embeddings=True)
    return vec.astype(np.float32).tolist()

def search_issues(query_text: str, number_outputs: int = 5):
    qvec = embed(query_text)

    resp = es.search(
        index=INDEX_NAME,
        size=number_outputs,
        query={
            "script_score": {
                "query": {"match_all": {}},
                "script": {
                    "source": "cosineSimilarity(params.qvec, 'embedding') + 1.0",
                    "params": {"qvec": qvec},
                },
            }
        }
    )

    hits = resp["hits"]["hits"]
    return [
        {
            "score": h["_score"],
            "IssueID": h["_source"].get("IssueID"),
            "Title": h["_source"].get("Title"),
            "Description": h["_source"].get("Description"),
            "Labels": h["_source"].get("Labels"),
            "Assigned": h["_source"].get("Assigned"),
            "Committers": h["_source"].get("Committers"),
        }
        for h in hits
    ]

def print_retrieved_information(response: {str}):
    pass

def search_index_with_additional_information(query: str):
    pass

if __name__ == "__main__":
    results = search_issues("validate that flush frequency must be positive", number_outputs=5)
