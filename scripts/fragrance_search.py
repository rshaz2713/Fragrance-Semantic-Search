import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from vector_utils import to_pgvector

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def search_perfumes(conn, query_vector):
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT p.name, h.name AS house,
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
    print("Fragrance Semantic Search")
    print("Describe a fragrance to find similar perfumes.")
    print("Type 'quit' or 'exit' to close the application.\n")

    model = SentenceTransformer(MODEL_NAME)

    with psycopg.connect(
        host=os.environ["HOST"],
        port=os.environ["PORT"],
        dbname=os.environ["DATABASE"],
        user=os.environ["PGUSER"],
        password=os.environ["PASSWORD"],
    ) as conn:

        while True:
            query = input("\nDescribe a fragrance: ").strip()

            if query.lower() in ("quit", "exit"):
                print("Goodbye.")
                break

            if not query:
                print("Please enter a fragrance description.")
                continue

            query_vector = model.encode(
                query,
                normalize_embeddings=True,
            )

            assert len(query_vector) == 384

            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT p.name, h.name AS house,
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
                    (
                        to_pgvector(query_vector),
                        to_pgvector(query_vector),
                    ),
                )

                results = cur.fetchall()

            if not results:
                print("No matching fragrances found.")
                continue

            print("\nTop 10 fragrance matches:\n")

            for rank, (name, house, similarity) in enumerate(
                results, start=1
            ):
                print(
                    f"{rank}. {name} | {house} "
                    f"| Similarity: {similarity:.4f}"
                )


if __name__ == "__main__":
    main()
