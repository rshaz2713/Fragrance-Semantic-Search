import os
import statistics
import time
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from vector_utils import to_pgvector

PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_ROOT / ".env")

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
# Dimensions were always kept at 384

# These are the natural language queries used for evaluation.
# You can swap them with different ones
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
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute("SET LOCAL enable_indexscan = off;")
            cur.execute(
                """
                SELECT perfume_id FROM perfume
                    WHERE embedding IS NOT NULL
                    ORDER BY embedding <=> %s::vector
                    LIMIT 10;
                """,
                (to_pgvector(query_vector),)
            )

            return [row[0] for row in cur.fetchall()]


def hnsw_search(conn, query_vector, ef_search):
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute("SET LOCAL enable_seqscan = off;")
            cur.execute(
                "SELECT set_config('hnsw.ef_search', %s, true);",
                (str(ef_search),),
            )

            cur.execute(
                """
                SELECT perfume_id FROM perfume
                    WHERE embedding IS NOT NULL
                    ORDER BY embedding <=> %s::vector
                    LIMIT 10;
                """,
                (to_pgvector(query_vector),),
            )

            return [row[0] for row in cur.fetchall()]


def measure_sql_latency(conn, query_vectors, ef_search=None, repetitions=20):
    timings = []

    # Prepare vectors before starting timer
    vectors = [to_pgvector(vector) for vector in query_vectors]

    with conn.transaction():
        with conn.cursor() as cur:
            if ef_search is None:
                cur.execute("SET LOCAL enable_indexscan = off;")
            else:
                cur.execute("SET LOCAL enable_seqscan = off;")
                cur.execute(
                    "SELECT set_config('hnsw.ef_search', %s, true);",
                    (str(ef_search),),
                )

            for vector in vectors:
                # Warm up each query before measurement
                for _ in range(3):
                    cur.execute(
                        """
                        SELECT perfume_id FROM perfume
                            WHERE embedding IS NOT NULL
                            ORDER BY embedding <=> %s::vector
                            LIMIT 10;
                        """,
                        (vector,),
                    )

                for _ in range(repetitions):
                    start = time.perf_counter()

                    cur.execute(
                        """
                        SELECT perfume_id FROM perfume
                            WHERE embedding IS NOT NULL
                            ORDER BY embedding <=> %s::vector
                            LIMIT 10;
                        """,
                        (vector,),
                    )
                    cur.fetchall()

                    elapsed_ms = (time.perf_counter() - start) * 1000
                    timings.append(elapsed_ms)

    return statistics.median(timings)


def explain_search(conn, query_vector, use_hnsw=False):
    with conn.transaction():
        with conn.cursor() as cur:
            if use_hnsw:
                cur.execute("SET LOCAL enable_seqscan = off;")
                cur.execute(
                    "SELECT set_config('hnsw.ef_search', %s, true);",
                    ("40",),
                )
            else:
                cur.execute("SET LOCAL enable_indexscan = off;")

            cur.execute(
                """
                EXPLAIN (ANALYZE, BUFFERS)
                SELECT perfume_id FROM perfume
                    WHERE embedding IS NOT NULL
                    ORDER BY embedding <=> %s::vector
                    LIMIT 10;
                """,
                (to_pgvector(query_vector),),
            )

            return "\n".join(row[0] for row in cur.fetchall())


def main():

    model = SentenceTransformer(MODEL_NAME)

    embeddings = model.encode(
        QUERIES,
        normalize_embeddings=True,
        show_progress_bar=True
    )
    
    assert len(embeddings) == len(QUERIES)
    assert all(len(vector) == 384 for vector in embeddings)

    print(f"Generated {len(embeddings)} query embeddings")

    with psycopg.connect(
        host=os.environ["HOST"],
        port=os.environ["PORT"],
        dbname=os.environ["DATABASE"],
        user=os.environ["PGUSER"],
        password=os.environ["PASSWORD"]
    ) as conn:

        for ef_search in (10, 40, 100):
            total_matches = 0

            print(f"\nHNSW evaluation: ef_search={ef_search}")

            for query, embedding in zip(QUERIES, embeddings):
                exact_ids = exact_search(conn, embedding)
                hnsw_ids = hnsw_search(conn, embedding, ef_search)

                matches = len(set(exact_ids) & set(hnsw_ids))
                recall = matches / len(exact_ids)

                total_matches += matches

                print(f"\nQuery: {query}")
                print(f"Recall@10: {recall:.3f} ({matches}/10)")

            average_recall = total_matches / (len(QUERIES) * 10)

            print(
                f"\nOverall recall@10 at ef_search={ef_search}: "
                f"{average_recall:.3f}"
            )

        print("\nEXACT EXECUTION PLAN")
        print(explain_search(conn, embeddings[0]))

        print("\nHNSW EXECUTION PLAN (ef_search=40)")
        print(explain_search(conn, embeddings[0], use_hnsw=True))

        print("\nSQL retrieval latency (median milliseconds)")

        exact_ms = measure_sql_latency(conn, embeddings)
        print(f"Exact: {exact_ms:.3f} ms")

        for ef_search in (10, 40, 100):
            hnsw_ms = measure_sql_latency(
                conn,
                embeddings,
                ef_search=ef_search,
            )
            print(f"HNSW ef_search={ef_search}: {hnsw_ms:.3f} ms")



if __name__ == "__main__":
    main()
