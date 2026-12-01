import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer


load_dotenv(Path(__file__).resolve().parent.parent / ".env")

MODEL_NAME= "sentence-transformers/all-MiniLM-L6-v2"


def to_pgvector(values):
    return "[" + ",".join(f"{x:.6f}" for x in values) + "]"


def search_perfumes(conn, query_vector):
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT
                p.name,
                h.name AS house,
                ROUND(
                    (1 - (p.embedding <=> %s::vector))::numeric,
                    4
                ) AS cosine_similarity
            FROM perfume p
            JOIN house h ON p.house_id = h.house_id
            WHERE p.embedding IS NOT NULL
            ORDER BY p.embedding <=> %s::vector
            LIMIT 10;
            """,
            (to_pgvector(query_vector), to_pgvector(query_vector))
        )

        return cur.fetchall()


def main():
    print("Fragrance semantic search")

    model = SentenceTransformer(MODEL_NAME)

    query = input("\nDescribe the fragrance you're looking for: ").strip()

    if not query:
        print("Search query cannot be empty.")
        return
    
    query_vector = model.encode(
        query,
        normalize_embeddings=True
    )

    print(f"Query: {query}")
    print(f"Embedding dimensions: {len(query_vector)}")

    with psycopg.connect(
        host=os.environ["HOST"],
        port=os.environ["PORT"],
        dbname=os.environ["DATABASE"],
        user=os.environ["PGUSER"],
        password=os.environ["PASSWORD"]
    ) as conn:

        results = search_perfumes(conn, query_vector)

        print("\nTop 10 matching fragrances:\n")

        for rank, (name, house, similarity) in enumerate(results, start=1):
            print(f"{rank}. {name} by {house} | Similarity: {similarity}")


if __name__ == "__main__":
    main()
