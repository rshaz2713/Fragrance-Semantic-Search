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


if __name__ == "__main__":
    main()
