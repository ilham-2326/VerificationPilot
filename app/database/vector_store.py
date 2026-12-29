import json
from pathlib import Path

import chromadb


# Project directory
BASE_DIR = Path(__file__).resolve().parents[2]

# File containing fictional guidelines
GUIDELINES_PATH = (
    BASE_DIR / "data" / "guidelines" / "guidelines.json"
)

# Local vector database
DB_PATH = BASE_DIR / "data" / "chroma_db"

COLLECTION_NAME = "verification_guidelines"


# Read guidelines from JSON
def load_guidelines() -> list[dict]:

    with GUIDELINES_PATH.open(
        "r",
        encoding="utf-8"
    ) as file:

        guidelines = json.load(file)

    return guidelines


# Create or retrieve ChromaDB collection
def get_collection():

    client = chromadb.PersistentClient(
        path=str(DB_PATH)
    )

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    return collection


# Generate embeddings and store guidelines
def index_guidelines() -> int:

    guidelines = load_guidelines()

    collection = get_collection()

    ids = []
    documents = []
    metadatas = []

    for guideline in guidelines:

        ids.append(guideline["id"])

        documents.append(guideline["text"])

        metadatas.append({
            "category": guideline["category"],
            "issue": guideline["issue"],
            "recommendation": guideline["recommendation"]
        })

    collection.upsert(
        ids=ids,
        documents=documents,
        metadatas=metadatas
    )

    return collection.count()


if __name__ == "__main__":

    total = index_guidelines()

    print("Guidelines indexed successfully.")
    print(f"Total guidelines: {total}")