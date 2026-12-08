
from src.retrieval.vector_store import search_similar_logs


def build_rag_context(query_text, n_results=3):
    """
    Retrieve relevant logs and prepare context for an LLM.

    Args:
        query_text: Incident description or investigation query.
        n_results: Maximum number of relevant logs to retrieve.

    Returns:
        Dictionary containing the query, retrieved evidence,
        and formatted context.
    """

    if not isinstance(query_text, str) or not query_text.strip():
        raise ValueError("Query text cannot be empty.")

    # Step 1: Retrieve similar logs from ChromaDB
    search_results = search_similar_logs(
        query_text,
        n_results=n_results
    )

    # Step 2: Prepare retrieved evidence
    retrieved_evidence = []

    for result in search_results:
        retrieved_evidence.append({
            "log": result["log"],
            "cosine_distance": result["distance"],
            "metadata": result["metadata"]
        })

    # Step 3: Build context for future LLM analysis
    context_parts = [
        "INCIDENT INVESTIGATION CONTEXT",
        f"Incident query: {query_text}",
        "",
        "RETRIEVED LOG EVIDENCE:"
    ]

    if retrieved_evidence:
        for index, evidence in enumerate(
            retrieved_evidence,
            start=1
        ):
            context_parts.append(
                f"{index}. {evidence['log']}"
            )
            context_parts.append(
                f"   Cosine distance: "
                f"{evidence['cosine_distance']:.4f}"
            )
    else:
        context_parts.append(
            "No relevant historical logs were found."
        )

    context = "\n".join(context_parts)

    # Step 4: Return the complete RAG result
    return {
        "query": query_text,
        "retrieved_count": len(retrieved_evidence),
        "retrieved_evidence": retrieved_evidence,
        "context": context
    }
