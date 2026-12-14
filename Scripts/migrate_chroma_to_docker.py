
import chromadb
import json
import urllib.request
import urllib.error


LOCAL_DB_PATH = "chroma_db"
DOCKER_CONTAINER = "incident-api"
DOCKER_DB_PATH = "/app/chroma_db"


def migrate_records():
    print("Connecting to local ChromaDB...")

    local_client = chromadb.PersistentClient(
        path=LOCAL_DB_PATH
    )

    local_collection = local_client.get_collection(
        name="production_logs"
    )

    records = local_collection.get(
        include=[
            "documents",
            "embeddings",
            "metadatas"
        ]
    )

    if not records["ids"]:
        raise RuntimeError("No local records found.")

    print("Local records:", len(records["ids"]))

    payload = {
        "ids": records["ids"],
        "documents": records["documents"],
        "embeddings": records["embeddings"].tolist(),
        "metadatas": records["metadatas"]
    }

    # Transfer data through Docker's Python interpreter.
    script = r'''
import chromadb
import json
import sys

payload = json.load(sys.stdin)

client = chromadb.PersistentClient(
    path="/app/chroma_db"
)

collection = client.get_or_create_collection(
    name="production_logs",
    metadata={"hnsw:space": "cosine"}
)

existing = set(
    collection.get()["ids"]
)

new_records = [
    index for index, record_id in enumerate(payload["ids"])
    if record_id not in existing
]

if new_records:
    collection.add(
        ids=[payload["ids"][i] for i in new_records],
        documents=[payload["documents"][i] for i in new_records],
        embeddings=[payload["embeddings"][i] for i in new_records],
        metadatas=[payload["metadatas"][i] for i in new_records]
    )

print("Existing records:", len(existing))
print("New records inserted:", len(new_records))
print("Total Docker records:", collection.count())
'''

    print("Preparing Docker migration...")

    request = urllib.request.Request(
        url="http://localhost:8000/health",
        method="GET"
    )

    with urllib.request.urlopen(request, timeout=10):
        pass

    # Execute the import script inside the API container.
    import subprocess

    result = subprocess.run(
        [
            "docker",
            "exec",
            "-i",
            DOCKER_CONTAINER,
            "python",
            "-c",
            script
        ],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        check=True
    )

    print("\nMigration result:")
    print(result.stdout)

    if result.stderr:
        print("Docker messages:")
        print(result.stderr)


if __name__ == "__main__":
    migrate_records()
