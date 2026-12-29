#searches for relebelt guidelines 
#two types of searches 
# 1. SEMANTIC SEARCH : SEARCH GUIDELINES USING NATURAL LANGUAGE 
# 2. METADATA FILTERED SEARCH : RESTRICT SEARCH TO A KNOWN ISSUE FROM UR EXISTING TOOLS 
import json 
import json

from app.database.vector_store import get_collection


# Search for relevant guidelines
def retrieve_guidelines(
    query: str,
    top_k: int = 3,
    issue: str | None = None
) -> list[dict]:

    # Check for empty query
    if not query or not query.strip():
        raise ValueError("Query cannot be empty.")

    # Check number of requested results
    if top_k < 1:
        raise ValueError("top_k must be at least 1.")

    # Connect to ChromaDB
    collection = get_collection()

    count = collection.count()

    if not count:
        raise RuntimeError(
            "No guidelines indexed. Run the indexing script."
        )

    # Perform semantic search
    results = collection.query(
        query_texts=[query],
        n_results=min(top_k, count),
        where={"issue": issue} if issue is not None else None,
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    # Store formatted results
    guidelines = []

    for i, code in enumerate(results["ids"][0]):

        guidelines.append({
            "guideline_id": code,
            "guideline": results["documents"][0][i],
            **results["metadatas"][0][i],
            "distance": round(
                float(results["distances"][0][i]), 4
            )
        })

    return guidelines


# Test retrieval
if __name__ == "__main__":

    queries = [
        "The document photograph is blurry.",
        "The expiry date cannot be read.",
        "The identification document has expired.",
        "The image is very dark."
    ]

    for query in queries:

        print(f"\nQuery: {query}")

        results = retrieve_guidelines(
            query,
            top_k=3
        )

        print(json.dumps(results, indent=4))