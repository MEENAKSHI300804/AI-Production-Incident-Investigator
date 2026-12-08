
from src.retrieval.rag_pipeline import build_rag_context


def run_rag_pipeline():

    # Example production incident
    incident_query = "Database request is taking too long"

    print("\nRAG PIPELINE")
    print("==============================")

    # Build RAG context
    result = build_rag_context(
        query_text=incident_query,
        n_results=3
    )

    # Display incident query
    print("\nIncident Query:")
    print(result["query"])

    # Display retrieved count
    print("\nRetrieved Logs:")
    print(result["retrieved_count"])

    # Display evidence
    print("\nRetrieved Evidence:")
    print("------------------------------")

    for index, evidence in enumerate(
        result["retrieved_evidence"],
        start=1
    ):
        print(f"\nResult {index}")
        print("Log:", evidence["log"])
        print(
            "Cosine Distance:",
            round(evidence["cosine_distance"], 4)
        )

    # Display final context
    print("\nFINAL RAG CONTEXT")
    print("==============================")
    print(result["context"])


if __name__ == "__main__":
    run_rag_pipeline()
