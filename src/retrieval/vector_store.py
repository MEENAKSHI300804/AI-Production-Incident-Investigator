
import uuid

import chromadb

from src.retrieval.embedding_generator import (
    generate_embeddings,
    generate_embedding
)


# Create a persistent ChromaDB database
client = chromadb.PersistentClient(
    path="chroma_db"
)

# Create or access the log collection
collection = client.get_or_create_collection(
    name="production_logs",
    metadata={"hnsw:space": "cosine"}
)


def store_logs(logs):
    """
    Generate embeddings and store log messages in ChromaDB.

    Prevents duplicate log messages from being inserted.
    """

    if not logs:
        return 0

    if not all(
        isinstance(log, str) and log.strip()
        for log in logs
    ):
        raise ValueError("All logs must be non-empty strings.")

    # Remove duplicates within the incoming batch
    unique_logs = list(dict.fromkeys(logs))

    # Retrieve existing log messages
    existing_records = collection.get(
        include=["documents"]
    )

    existing_logs = set(
        existing_records["documents"] or []
    )

    # Identify logs that are not already stored
    new_logs = [
        log for log in unique_logs
        if log not in existing_logs
    ]

    # Do not insert anything if all logs already exist
    if not new_logs:
        return 0

    # Generate embeddings for new logs
    embeddings = generate_embeddings(new_logs)

    # Generate unique IDs
    ids = [
        str(uuid.uuid4())
        for _ in new_logs
    ]

    # Store logs, embeddings and metadata
    collection.add(
        ids=ids,
        documents=new_logs,
        embeddings=embeddings,
        metadatas=[
            {"source": "day12_demo"}
            for _ in new_logs
        ]
    )

    return len(new_logs)


def search_similar_logs(query_text, n_results=3):
    """
    Search ChromaDB for logs semantically similar to a query.
    """

    if not isinstance(query_text, str) or not query_text.strip():
        raise ValueError("Query text cannot be empty.")

    if (
        not isinstance(n_results, int)
        or isinstance(n_results, bool)
        or n_results <= 0
    ):
        raise ValueError("n_results must be a positive integer.")

    total_logs = collection.count()

    if total_logs == 0:
        return []

    # Generate embedding for search query
    query_embedding = generate_embedding(query_text)

    # Search ChromaDB
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(n_results, total_logs)
    )

    matches = []

    for document, distance, metadata in zip(
        results["documents"][0],
        results["distances"][0],
        results["metadatas"][0]
    ):
        matches.append({
            "log": document,
            "distance": distance,
            "metadata": metadata
        })

    return matches


if __name__ == "__main__":

    sample_logs = [
        "Database connection timeout",
        "Database connection refused",
        "Payment gateway unavailable",
        "Payment transaction failed",
        "API internal server error",
        "Order validation failed"
    ]

    # Store logs
    stored_count = store_logs(sample_logs)

    print("\nCHROMADB VECTOR STORAGE")
    print("=======================")

    print("New logs stored:", stored_count)
    print("Total logs in database:", collection.count())

    # Search for similar logs
    query = "Database request is taking too long"

    print("\nSEARCH QUERY:", query)
    print("-----------------------")

    search_results = search_similar_logs(
        query,
        n_results=3
    )

    for index, result in enumerate(search_results, start=1):

        print(f"\nResult {index}")
        print("Log:", result["log"])
        print(
            "Cosine distance:",
            round(result["distance"], 4)
        )
