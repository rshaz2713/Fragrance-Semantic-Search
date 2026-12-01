from pathlib import Path

from sentence_transformers import SentenceTransformer


PROJECT_ROOT = Path(__file__).resolve().parent.parent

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


if __name__ == "__main__":
    main()
