
from src.llm.ollama_client import generate_response
from src.llm.investigation_prompt import build_investigation_prompt


def build_incident_prompt(investigation_report):
    """
    Prepare historical retrieval context and build an
    AI investigation advisor prompt.

    Verified incident facts remain the responsibility
    of the Python investigation pipeline.
    """

    if not isinstance(investigation_report, dict):
        raise ValueError("Investigation report must be a dictionary.")

    incident_query = investigation_report.get("rag_query")
    predicted_root_cause = investigation_report.get(
        "predicted_root_cause"
    )
    confidence_percentage = investigation_report.get(
        "confidence_percentage"
    )

    if not isinstance(incident_query, str) or not incident_query.strip():
        raise ValueError("Incident query is missing.")

    if (
        not isinstance(predicted_root_cause, str)
        or not predicted_root_cause.strip()
    ):
        raise ValueError("Predicted root cause is missing.")

    if confidence_percentage is None:
        raise ValueError("Confidence percentage is missing.")

    if (
        isinstance(confidence_percentage, bool)
        or not isinstance(confidence_percentage, (int, float))
    ):
        raise ValueError("Confidence percentage must be numeric.")

    if not 0 <= confidence_percentage <= 100:
        raise ValueError("Confidence percentage must be between 0 and 100.")

    historical_evidence = investigation_report.get(
        "rag_retrieved_evidence"
    )

    if not isinstance(historical_evidence, list):
        raise ValueError("Retrieved evidence must be a list.")

    historical_evidence_lines = []

    for item in historical_evidence:

        if not isinstance(item, dict):
            raise ValueError(
                "Each historical evidence item must be a dictionary."
            )

        if "log" not in item or "cosine_distance" not in item:
            raise ValueError(
                "Historical evidence must contain log and cosine_distance."
            )

        log = item["log"]
        cosine_distance = item["cosine_distance"]

        if not isinstance(log, str):
            raise ValueError("Historical log must be a string.")

        if (
            isinstance(cosine_distance, bool)
            or not isinstance(cosine_distance, (int, float))
        ):
            raise ValueError("Cosine distance must be numeric.")

        metadata = item.get("metadata", {})

        historical_evidence_lines.append(
            f"Historical log: {log}\n"
            f"Cosine distance: {cosine_distance}\n"
            f"Metadata: {metadata}"
        )

    retrieved_context = (
        "\n\n".join(historical_evidence_lines)
        if historical_evidence_lines
        else "No historical evidence retrieved."
    )

    return build_investigation_prompt(
        incident_query=incident_query,
        retrieved_context=retrieved_context,
        predicted_root_cause=predicted_root_cause,
        confidence_percentage=confidence_percentage
    )


def investigate_incident(investigation_report):
    """
    Generate AI investigation advice using the advisor prompt.
    """

    prompt = build_incident_prompt(investigation_report)

    return generate_response(prompt)
