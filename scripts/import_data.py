import csv
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv


load_dotenv(Path(__file__).resolve().parent.parent / ".env")


def import_houses(conn):
    csv_path = Path(__file__).resolve().parent.parent / "data" / "houses.csv"

    with open(csv_path, newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        with conn.cursor() as cur:
            for row in reader:
                cur.execute(
                    """
                    INSERT INTO house (
                        house_id, name, founded, country,
                        type, overview, url
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (house_id) DO NOTHING
                    """,
                    (
                        row["id"],
                        row["name"],
                        int(row["founded"]) if row["founded"] else None,
                        row["country"] or None,
                        row["type"] or None,
                        row["portrait"] or None,
                        row["url"] or None
                    )
                )

    print("Successfully imported houses")


def main():
    with psycopg.connect(
        host=os.environ["HOST"],
        port=os.environ["PORT"],
        dbname=os.environ["DATABASE"],
        user=os.environ["PGUSER"],
        password=os.environ["PASSWORD"]
    ) as conn:
        import_houses(conn)


if __name__ == "__main__":
    main()
