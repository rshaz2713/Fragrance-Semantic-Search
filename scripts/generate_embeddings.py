from pathlib import Path

from dotenv import load_dotenv


load_dotenv(Path(__file__).resolve().parent.parent / ".env")

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def main():
    print("Fragrance embedding generator")
    print(f"Embedding model: {MODEL_NAME}")


if __name__ == "__main__":
    main()
