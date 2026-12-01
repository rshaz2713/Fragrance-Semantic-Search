
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from vector_utils import to_pgvector

PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_ROOT / ".env")

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
DIMENSIONS = 384

QUERIES = [
    "A warm, spicy fragrance with amber and oud",
    "A fresh citrus fragrance for a hot summer afternoon",
    "A rich vanilla and tobacco scent for winter evenings",
    "A soft floral perfume with rose and jasmine",
    "A smoky leather fragrance with woody notes",
    "A clean, aquatic fragrance for everyday wear",
    "A sweet gourmand perfume with caramel and vanilla",
    "An earthy green fragrance with vetiver and moss",
]


def exact_search(conn, query_vector):
    with conn.cursor() as cur:
        cur.execute("SET LOCAL enable_indexscan = off;")
        cur.execute(
            """
            SELECT perfume_id
            FROM perfume
            WHERE embedding IS NOT NULL
            ORDER BY embedding <=> %s::vector
            LIMIT 10;
            """,
            (to_pgvector(query_vector),)
        )

        return [row[0] for row in cur.fetchall()]


def main():

    model = SentenceTransformer(MODEL_NAME)

    embeddings = model.encode(
        QUERIES,
        normalize_embeddings=True,
        show_progress_bar=True
    )
    
    assert len(embeddings) == len(QUERIES)
    assert all(len(vector) == DIMENSIONS for vector in embeddings)

    print(f"Generated {len(embeddings)} query embeddings")
    print(f"Dimensions per query: {DIMENSIONS}")

    with psycopg.connect(
        host=os.environ["HOST"],
        port=os.environ["PORT"],
        dbname=os.environ["DATABASE"],
        user=os.environ["PGUSER"],
        password=os.environ["PASSWORD"]
    ) as conn:

        for query, embedding in zip(QUERIES, embeddings):
            matches = exact_search(conn, embedding)

            print(f"\nQuery: {query}")

            for rank, perfume_id in enumerate(matches, start=1):
                print(f"{rank}. {perfume_id}")


if __name__ == "__main__":
    main()
