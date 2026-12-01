import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv


load_dotenv(Path(__file__).resolve().parent.parent / ".env")

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def fetch_perfumes(conn):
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
        perfumes = fetch_perfumes(conn)
        print(f"Retrieved {len(perfumes)} perfumes")

        texts = []
        perfume_ids = []

        for perfume in perfumes:
            perfume_ids.append(perfume[0])
            texts.append(build_searchable_text(perfume))

        print(f"Prepared {len(texts)} searchable documents")
        print("\nFirst document:")
        print(texts[0])


if __name__ == "__main__":
    main()
