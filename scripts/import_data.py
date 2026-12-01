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
                        ON CONFLICT (house_id) DO NOTHING;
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


def import_perfumes(conn):
    csv_path = Path(__file__).resolve().parent.parent / "data" / "perfumes.csv"

    with open(csv_path, newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        with conn.cursor() as cur:
            for row in reader:
                cur.execute(
                    """
                    INSERT INTO perfume (
                        perfume_id, house_id, name, release_year,
                        concentration, family, secondary_family,
                        character, description, url
                    )
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        ON CONFLICT (perfume_id) DO NOTHING;
                    """,
                    (
                        row["id"],
                        row["house_id"],
                        row["name"],
                        int(row["year"]) if row["year"] else None,
                        row["concentration"] or None,
                        row["family"] or None,
                        row["secondary_family"] or None,
                        row["character"] or None,
                        row["description"] or None,
                        row["url"] or None
                    )
                )

    print("Successfully imported perfumes")


def import_perfume_notes(conn):
    csv_path = Path(__file__).resolve().parent.parent / "data" / "perfumes.csv"

    with open(csv_path, newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        with conn.cursor() as cur:
            for row in reader:
                perfume_id = row["id"]

                # Notes are semicolon-delimited
                notes = row["notes"].split(";")

                for note in notes:
                    note = note.strip()

                    # Disregard empty notes
                    if not note:
                        continue

                    cur.execute(
                        """
                        INSERT INTO perfume_note (perfume_id, note)
                            VALUES (%s, %s)
                            ON CONFLICT (perfume_id, note) DO NOTHING;
                        """,
                        (perfume_id, note)
                    )

    print("Successfully imported perfume notes")


def main():
    with psycopg.connect(
        host=os.environ["HOST"],
        port=os.environ["PORT"],
        dbname=os.environ["DATABASE"],
        user=os.environ["PGUSER"],
        password=os.environ["PASSWORD"]
    ) as conn:
        import_houses(conn)
        import_perfumes(conn)
        import_perfume_notes(conn)


if __name__ == "__main__":
    main()
