import pandas as pd
from elasticsearch import Elasticsearch, helpers, exceptions
from sentence_transformers import SentenceTransformer
import numpy as np

# ENVIRONMENT CONFIGURATION
HOST = "localhost"
PORT = 9200
SCHEME = "http"
INDEX_NAME = "test-lab"
CSV_FILE = "sample_issues_test.csv"
EMBED_MODEL_NAME = "all-MiniLM-L6-v2"
NROWS = 45

def create_client():
    nodes = [{"host": HOST, "port": PORT, "scheme": SCHEME}]
    return Elasticsearch(nodes)

es = create_client()

try:
    if not es.ping():
        raise ValueError("Connection failed, ensure Elasticsearch is running")
except exceptions.ConnectionError as e:
    print(f"ConnectionError: {e}")
    raise SystemExit(1)

model = SentenceTransformer(EMBED_MODEL_NAME)
EMBED_DIM = model.get_sentence_embedding_dimension()

def embed(text: str) -> list[float]:
    vec = model.encode(text, normalize_embeddings=True)
    return vec.astype(np.float32).tolist()

def create_index():
    mapping = {
        "settings": {"number_of_shards": 1, "number_of_replicas": 0},
        "mappings": {
            "properties": {
                "IssueID":    {"type": "keyword"},
                "Title":      {"type": "text"},
                "Description":{"type": "text"},
                "Comments":   {"type": "text"},
                "Labels":     {"type": "keyword"},
                "Assigned":   {"type": "keyword"},
                "Committers": {"type": "keyword"},
                "embedding": {
                    "type": "dense_vector",
                    "dims": EMBED_DIM
                }
            }
        }
    }

    if es.indices.exists(index=INDEX_NAME):
        print(f"Index '{INDEX_NAME}' already exists.")
        return

    es.indices.create(index=INDEX_NAME, body=mapping)
    print(f"Created index '{INDEX_NAME}'")

def populate_index():
    df = pd.read_csv(CSV_FILE, nrows=NROWS)
    df = df.drop_duplicates(subset=["IssueID"], keep="last")

    def generate_docs(dataframe):
        for _, row in dataframe.iterrows():
            title = str(row.get("Title", "") or "")
            text_for_embedding = (title).strip()
            vec = embed(text_for_embedding) if text_for_embedding else embed(title)

            yield {
                "_index": INDEX_NAME,
                "_source": {
                    "IssueID": row.get("IssueID"),
                    "Title": title,
                    "Description": row.get("Description", ""),
                    "Comments": str(row.get("Comments", "") or ""),
                    "Labels": row.get("Labels"),
                    "Assigned": row.get("Assigned"),
                    "Committers": row.get("Committers"),
                    "embedding": vec
                }
            }

    helpers.bulk(es, generate_docs(df))
    es.indices.refresh(index=INDEX_NAME)
    print(f"Ingested {len(df)} documents into '{INDEX_NAME}'")

def delete_index(index_name: str):
    #Deal with possible exceptions that could be thrown.
    pass

if __name__ == "__main__":
    create_index()
    populate_index()
