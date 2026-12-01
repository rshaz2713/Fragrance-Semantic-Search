import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer


load_dotenv(Path(__file__).resolve().parent.parent / ".env")

MODEL_NAME= "sentence-transformers/all-MiniLM-L6-v2"


def main():
    print("Fragrance semantic search")

    model = SentenceTransformer(MODEL_NAME)

    query = "A warm, spicy fragrance with amber and oud"
    query_vector = model.encode(
        query,
        normalize_embeddings=True
    )

    print(f"Query: {query}")
    print(f"Embedding dimensions: {len(query_vector)}")


if __name__ == "__main__":
    main()
