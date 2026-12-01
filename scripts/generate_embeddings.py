from sentence_transformers import SentenceTransformer

import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv


load_dotenv(Path(__file__).resolve().parent.parent / ".env")

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
DIMENSIONS = 384


def fetch_perfumes_needing_embeddings(conn):
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT
                p.perfume_id,
                p.name,
                h.name AS house_name,
                p.family,
                p.secondary_family,
                p.character,
                p.description,
                COALESCE(
                    STRING_AGG(n.note, '; ' ORDER BY n.note),
                    ''
                ) AS notes
            FROM perfume p
            JOIN house h
                ON p.house_id = h.house_id
            LEFT JOIN perfume_note n
                ON p.perfume_id = n.perfume_id
            WHERE p.embedding IS NULL
            GROUP BY p.perfume_id, h.name
            ORDER BY p.perfume_id;
            """
        )

        return cur.fetchall()


def build_searchable_text(perfume):
    (
        perfume_id,
        name,
        house,
        family,
        secondary_family,
        character,
        description,
        notes
    ) = perfume

    text = (
        f"Fragrance: {name}\n"
        f"House: {house}\n"
        f"Family: {family or ''}\n"
        f"Secondary family: {secondary_family or ''}\n"
        f"Character: {character or ''}\n"
        f"Notes: {notes}\n"
        f"Description: {description or ''}"
    )

    return text


def embed(texts):
    model = SentenceTransformer(MODEL_NAME)

    vectors = model.encode(
        texts,
        batch_size=64,
        normalize_embeddings=True,
        show_progress_bar=True
    )

    return [list(map(float, vector)) for vector in vectors]


def to_pgvector(values):
    return "[" + ",".join(f"{x:.6f}" for x in values) + "]"


def save_embeddings(conn, perfume_ids, embeddings):
    with conn.cursor() as cur:
        for perfume_id, embedding in zip(perfume_ids, embeddings):
            cur.execute(
                """
                UPDATE perfume
                SET embedding = %s::vector
                WHERE perfume_id = %s
                AND embedding IS NULL;
                """,
                (to_pgvector(embedding), perfume_id)
            )

    print(f"Saved {len(embeddings)} embeddings to PostgreSQL")


def main():
    print("Fragrance embedding generator")
    print(f"Embedding model: {MODEL_NAME}")

    with psycopg.connect(
        host=os.environ["HOST"],
        port=os.environ["PORT"],
        dbname=os.environ["DATABASE"],
        user=os.environ["PGUSER"],
        password=os.environ["PASSWORD"]
    ) as conn:
        perfumes = fetch_perfumes_needing_embeddings(conn)
        print(f"Retrieved {len(perfumes)} perfumes")

        if not perfumes:
            print("No new embeddings needed, all perfumes are set")
            return
    
        texts = []
        perfume_ids = []

        for perfume in perfumes:
            perfume_ids.append(perfume[0])
            texts.append(build_searchable_text(perfume))

        print(f"Prepared {len(texts)} searchable documents")
        print("\nFirst document:")
        print(texts[0] + "\n")

        embeddings = embed(texts)

        assert len(embeddings) == len(perfume_ids)
        assert all(len(vector) == DIMENSIONS for vector in embeddings)

        print(f"\nSuccessfully generated {len(embeddings)} embeddings")
        print(f"Dimensions: {DIMENSIONS}")

        save_embeddings(conn, perfume_ids, embeddings)


if __name__ == "__main__":
    main()
