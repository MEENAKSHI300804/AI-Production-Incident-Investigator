
from sentence_transformers import SentenceTransformer


# Load the pretrained embedding model
MODEL_NAME = "all-MiniLM-L6-v2"

model = SentenceTransformer(MODEL_NAME)


def generate_embedding(text):
    """
    Convert one text into a numerical embedding.
    """

    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    if not text.strip():
        raise ValueError("Input text cannot be empty.")

    embedding = model.encode(text)

    return embedding.tolist()


def generate_embeddings(texts):
    """
    Convert multiple texts into numerical embeddings.
    """

    if not texts:
        return []

    if not all(isinstance(text, str) and text.strip() for text in texts):
        raise ValueError("All inputs must be non-empty strings.")

    embeddings = model.encode(texts)

    return embeddings.tolist()


if __name__ == "__main__":

    sample_logs = [
        "Database connection timeout",
        "Database request took too long",
        "Payment gateway unavailable"
    ]

    vectors = generate_embeddings(sample_logs)

    print("EMBEDDING GENERATOR")
    print("===================")

    for log, vector in zip(sample_logs, vectors):
        print("\nLog:", log)
        print("Vector dimensions:", len(vector))
        print("First 5 values:", vector[:5])
