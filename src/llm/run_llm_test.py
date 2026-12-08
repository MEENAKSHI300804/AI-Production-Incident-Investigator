
from src.llm.ollama_client import generate_response
from src.llm.investigation_prompt import build_investigation_prompt


def run_llm_test():

    # Sample incident information
    incident_query = "Database connection timeout errors"

    retrieved_context = """
    RETRIEVED HISTORICAL LOG EVIDENCE:

    1. ERROR Database connection timeout
    2. ERROR Database connection refused
    3. ERROR Database connection timeout

    These logs indicate database connectivity problems.
    """

    predicted_root_cause = "Database Connection Failure"
    confidence_percentage = 67

    # Build grounded investigation prompt
    prompt = build_investigation_prompt(
        incident_query=incident_query,
        retrieved_context=retrieved_context,
        predicted_root_cause=predicted_root_cause,
        confidence_percentage=confidence_percentage
    )

    print("\nAI PRODUCTION INCIDENT INVESTIGATOR")
    print("=" * 45)

    print("\nSending grounded investigation prompt to Qwen...")

    # Generate AI response
    response = generate_response(prompt)

    print("\nAI INVESTIGATION REPORT")
    print("=" * 45)

    print(response)


if __name__ == "__main__":
    run_llm_test()
