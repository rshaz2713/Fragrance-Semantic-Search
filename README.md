# Fragrance Semantic Search

A CLI app with PostgreSQL and pgvector-based for searching fragrances using natural-language descriptions. The idea is to let users search by the kind of scent they want without needing to know specific perfume names/notes beforehand.

The system combines a relational database of fragrance houses, perfumes, and notes with semantic vector search. Users can describe a scent (e.g., "a warm spicy fragrance with amber and oud").

Tech Stack:
* PostgreSQL 18 and pgvector 0.8.2
* Python, psycopg for data ingestion + queries
* Sentence Transformers (all-MiniLM-L6-v2) for embeddings
* HNSW indexing for approx. cosine-distance search
* Docker Compose and GitHub Actions

![Fragrance search example](assets/search-example.png)

## File Structure

```
sql/schema.sql                  Database schema and constraints
sql/hnsw_index.sql              HNSW cosine-distance index
sql/concurrency_session_a.sql   Concurrency demo (Session A)
sql/concurrency_session_b.sql   Concurrency demo (Session B)
scripts/import_data.py          CSV ingestion
scripts/generate_embeddings.py  Document embeddings
scripts/fragrance_search.py     Interactive semantic search
scripts/evaluate_search.py      Search evaluation
scripts/vector_utils.py         Shared vector serialization
```

## Dataset and Embeddings

This project uses the 10/29/2026 snapshot of the [Scento Perfume Database](https://huggingface.co/datasets/scento/perfume-database). (See bottom of README.md for license)

The collection contains 160 fragrance houses, 1,479 perfumes and 12,271 perfume-note relationships. Embeddings were generated with 384 dimensions using this data. 

There are limitations. The dataset is small and HNSW didn't show a meaningful latency improvement over exact search from experiments. Most importantly, embedding similarity doesn't guarantee that every retrieved fragrance matches your preferences

## Schema Design

The relational schema, defined in [schema.sql](sql/schema.sql), consists of 3 tables:
* `house`: fragrance houses and associated metadata
* `perfume`: fragrances, their descriptive attributes, and a `vector(384)` embedding column
* `perfume_note`: individual fragrance notes associated with perfumes

Each perfume belongs to one house and may have multiple notes. Notes are stored separately rather than as a repeating field in the `perfume` table.

## Local Setup

1. Requirements

Install Docker with Docker Compose and Python. Create and activate a virtual environment, then install dependencies:

``` bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

2. Start PostgreSQL

``` bash
docker compose up -d --wait
```

Docker Compose starts PostgreSQL with pgvector enabled in the container image. The database is accessible locally on port 5434.

3. Configure the application

Create a `.env` file in the project root:

```
HOST=127.0.0.1
PORT=5434
DATABASE=fragrance_project
PGUSER=postgres
PASSWORD=fragrance_local_dev
```

These credentials match the local development configuration in docker-compose.yml and are not to be used in production deployment.

4. Create the database schema

``` bash
docker compose exec -T db psql \
  -v ON_ERROR_STOP=1 \
  -U postgres \
  -d fragrance_project < sql/schema.sql
```

5. Import the fragrance dataset

Download the dataset and place `houses.csv` and `perfumes.csv` in the `data/` directory. For identical records, use the 10/29/2026 dataset snapshot. Then import the data:

``` bash
python scripts/import_data.py
```

6. Generate embeddings

``` bash
python scripts/generate_embeddings.py
```

This script constructs searchable descriptions from fragrance names, houses, families, characteristics, notes, and descriptions. It encodes these documents using all-MiniLM-L6-v2 and stores normalized 384-dimensional vectors in PostgreSQL.

The model may need to be downloaded on the first run.

7. Create the HNSW index

``` bash
docker compose exec -T db psql \
  -v ON_ERROR_STOP=1 \
  -U postgres \
  -d fragrance_project < sql/hnsw_index.sql
```

The index uses cosine-distance operator support with m = 16 and ef_construction = 64. The index is created after loading embeddings so it includes the populated collection.

8. Run semantic search

``` bash
python scripts/fragrance_search.py
```

Enter natural-language fragrance descriptions to retrieve the ten nearest perfumes ranked by cosine similarity. Multiple searches can be performed in one session. To exit, type `quit`

## Exact vs. HNSW Evaluation

The script compares exact search with HNSW using 8 natural-language queries. It measures recall@10 and median retrieval latency at `ef_search` values of 10, 40, and 100. Each method uses 3 warmup runs and 20 timed runs per query. Model loading and embedding generation are excluded from the latency measurements.

Run the evaluation:

```bash
python scripts/evaluate_search.py
```

You can use your own custom queries for different experimentation and results

## Concurrency

There are two SQL files demonstrating a non-repeatable read using two PostgreSQL sessions

Open two terminals and connect each to the database:

```bash
docker compose exec db psql -U postgres -d fragrance_project
```

Follow the comments in `concurrency_session_a.sql` and `concurrency_session_b.sql`, executing the statements in the indicated order. TF Oud Wood is used for this demonstration with its original description restored afterwards.

Under READ COMMITTED, Session A sees Session B's committed change on its second read. Under REPEATABLE READ, Session A continues to see the original description until the transaction ends.

## Dataset Attribution

Scento Perfume Database (October 29, 2026). Scento. https://www.scento.com/perfume-database

Dataset licensed under CC BY 4.0: https://creativecommons.org/licenses/by/4.0/

The fragrance data is attributed to Scento. The database schema, retrieval scripts, and evaluation implementation are developed for this project.
