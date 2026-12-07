
from sentence_transformers import util

from src.retrieval.embedding_generator import generate_embeddings


def calculate_similarity(text1, text2):
    """
    Calculate semantic similarity between two text messages.
    """

    embeddings = generate_embeddings([text1, text2])

    similarity = util.cos_sim(
        embeddings[0],
        embeddings[1]
    )

    return float(similarity.item())


if __name__ == "__main__":

    log_pairs = [
        (
            "Database connection timeout",
            "Database request took too long"
        ),
        (
            "Database connection timeout",
            "Payment gateway unavailable"
        ),
        (
            "Payment gateway unavailable",
            "Payment service is not responding"
        )
    ]

    print("\nCOSINE SIMILARITY ANALYSIS")
    print("==========================")

    for log1, log2 in log_pairs:

        score = calculate_similarity(log1, log2)

        print("\nLog 1:", log1)
        print("Log 2:", log2)
        print("Similarity score:", round(score, 4))
