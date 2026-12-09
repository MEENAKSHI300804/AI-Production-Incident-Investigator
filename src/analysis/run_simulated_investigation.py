
import json

from src.simulator.failure_simulator import (
    simulate_failure,
    save_simulation,
    FAILURE_SCENARIOS
)

from src.log_reader import (
    read_logs,
    extract_errors,
    count_errors,
    generate_incident_report
)

from src.preprocessing.log_preprocessor import preprocess_logs

from src.analysis.error_pattern_detector import (
    detect_repeated_errors,
    detect_errors_close_in_time
)

from src.analysis.root_cause_detector import diagnose_root_cause
from src.retrieval.rag_pipeline import build_rag_context
from src.llm.incident_investigator import investigate_incident


def build_verified_investigation(report):
    """Build factual investigation results using Python."""

    return {
        "scenario": report["scenario"],
        "incident_file": report["incident_file"],
        "total_logs": report["total_logs"],
        "total_errors": report["total_errors"],
        "error_frequency": report["error_frequency"],
        "most_frequent_error": report["most_frequent_error"],
        "repeated_errors": report["repeated_errors"],
        "time_based_patterns": report["time_based_patterns"],
        "predicted_root_cause": report["predicted_root_cause"],
        "diagnosis_method": report["diagnosis_method"],
        "diagnosis_scores": report["diagnosis_scores"],
        "unique_evidence_scores": report["unique_evidence_scores"],
        "supporting_evidence": report["supporting_evidence"],
        "confidence_percentage": report["confidence_percentage"],
        "confidence_level": report["confidence_level"],
        "investigation_note": report["investigation_note"]
    }


def build_historical_retrieval(report):
    """Preserve historical RAG results separately."""

    return {
        "method": report["rag_method"],
        "query": report["rag_query"],
        "retrieved_count": report["rag_retrieved_count"],
        "retrieved_evidence": report["rag_retrieved_evidence"]
    }


def add_llm_recommendations(report, include_llm):
    """Generate optional advisory recommendations using Qwen."""

    if not include_llm:
        return report

    print("\nGenerating AI recommendations using Qwen...")

    try:
        llm_result = investigate_incident(report)

        report["llm_analysis"] = llm_result
        report["llm_analysis_status"] = (
            "Completed - AI suggestions are unverified"
        )

    except (RuntimeError, ValueError) as error:
        report["llm_analysis_status"] = f"Failed: {error}"

        print("\nLLM investigation could not be completed.")
        print("Details:", error)

    return report


def collect_investigation_from_logs(
    raw_logs,
    incident_file="uploaded.log",
    scenario="uploaded",
    include_llm=False
):
    """
    Investigate externally supplied structured log entries.

    Uploaded logs must use:
    YYYY-MM-DD HH:MM:SS SEVERITY message
    """

    if not isinstance(raw_logs, list) or not raw_logs:
        raise ValueError("At least one log entry must be provided.")

    # Step 1: Clean and parse supplied logs.
    preprocessing_result = preprocess_logs(raw_logs)
    processed_logs = preprocessing_result["processed_logs"]

    if not processed_logs:
        raise ValueError(
            "No valid log entries were found. "
            "Expected format: YYYY-MM-DD HH:MM:SS SEVERITY message"
        )

    # Step 2: Convert parsed entries into standard log strings.
    logs = [
        f'{entry["timestamp"]} {entry["severity"]} {entry["message"]}'
        for entry in processed_logs
    ]

    # Step 3: Extract ERROR and CRITICAL entries.
    error_entries = [
        entry
        for entry in processed_logs
        if entry["severity"] in ("ERROR", "CRITICAL")
    ]

    error_logs = [
        f'{entry["timestamp"]} {entry["severity"]} {entry["message"]}'
        for entry in error_entries
    ]

    # Step 4: Calculate error frequency.
    error_frequency = {}

    for entry in error_entries:
        message = entry["message"]

        error_frequency[message] = (
            error_frequency.get(message, 0) + 1
        )

    most_frequent_error = (
        max(error_frequency, key=error_frequency.get)
        if error_frequency
        else None
    )

    # Step 5: Detect repeated and time-based patterns.
    repeated_errors = detect_repeated_errors(error_logs)

    time_patterns = detect_errors_close_in_time(
        error_logs,
        time_window=10
    )

    # Step 6: Perform rule-based diagnosis.
    diagnosis = diagnose_root_cause(error_logs)

    # Step 7: Prepare the historical retrieval query.
    rag_query = (
        str(most_frequent_error)
        if most_frequent_error
        else f"Production incident in {scenario} scenario"
    )

    # Step 8: Retrieve historical evidence.
    rag_result = build_rag_context(
        query_text=rag_query,
        n_results=3
    )

    # Step 9: Build the investigation report.
    report = {
        "scenario": scenario,
        "incident_file": incident_file,
        "total_logs": len(logs),
        "total_errors": len(error_logs),

        "raw_logs_count": preprocessing_result["total_logs"],
        "valid_logs_count": preprocessing_result["valid_logs_count"],
        "invalid_logs_count": preprocessing_result["invalid_logs_count"],

        "error_frequency": error_frequency,
        "most_frequent_error": most_frequent_error,
        "repeated_errors": repeated_errors,
        "time_based_patterns": time_patterns,

        "predicted_root_cause": diagnosis["predicted_failure"],
        "diagnosis_method": "Rule-based",
        "diagnosis_scores": diagnosis["scores"],
        "unique_evidence_scores": diagnosis["unique_evidence_scores"],
        "supporting_evidence": diagnosis["evidence"],
        "confidence_percentage": diagnosis["confidence_percentage"],
        "confidence_level": diagnosis["confidence_level"],
        "investigation_note": diagnosis["diagnosis_note"],

        "rag_method": (
            "Semantic retrieval using Sentence Transformers "
            "and ChromaDB"
        ),
        "rag_query": rag_result["query"],
        "rag_retrieved_count": rag_result["retrieved_count"],
        "rag_retrieved_evidence": rag_result["retrieved_evidence"],
        "rag_context": rag_result["context"],

        "llm_method": "Ollama with Qwen2.5 1.5B",
        "llm_analysis": None,
        "llm_analysis_status": "Not requested"
    }

    # Step 10: Build deterministic report sections.
    report["verified_investigation"] = (
        build_verified_investigation(report)
    )

    report["historical_retrieval"] = (
        build_historical_retrieval(report)
    )

    return add_llm_recommendations(report, include_llm)


def collect_legacy_investigation(
    logs,
    incident_file,
    scenario,
    include_llm=False
):
    """
    Preserve compatibility with older log formats and
    existing investigation tests.
    """

    error_logs = extract_errors(logs)
    error_frequency = count_errors(error_logs)

    incident_report = generate_incident_report(
        logs,
        error_logs,
        error_frequency
    )

    repeated_errors = detect_repeated_errors(error_logs)

    time_patterns = detect_errors_close_in_time(
        error_logs,
        time_window=10
    )

    diagnosis = diagnose_root_cause(error_logs)

    most_frequent_error = incident_report.get(
        "most_frequent_error"
    )

    rag_query = (
        str(most_frequent_error)
        if most_frequent_error
        else f"Production incident in {scenario} scenario"
    )

    rag_result = build_rag_context(
        query_text=rag_query,
        n_results=3
    )

    report = {
        "scenario": scenario,
        "incident_file": incident_file,
        "total_logs": len(logs),
        "total_errors": len(error_logs),

        "error_frequency": error_frequency,
        "most_frequent_error": most_frequent_error,

        "repeated_errors": repeated_errors,
        "time_based_patterns": time_patterns,

        "predicted_root_cause": diagnosis["predicted_failure"],
        "diagnosis_method": "Rule-based",
        "diagnosis_scores": diagnosis["scores"],
        "unique_evidence_scores": diagnosis["unique_evidence_scores"],
        "supporting_evidence": diagnosis["evidence"],
        "confidence_percentage": diagnosis["confidence_percentage"],
        "confidence_level": diagnosis["confidence_level"],
        "investigation_note": diagnosis["diagnosis_note"],

        "rag_method": (
            "Semantic retrieval using Sentence Transformers "
            "and ChromaDB"
        ),
        "rag_query": rag_result["query"],
        "rag_retrieved_count": rag_result["retrieved_count"],
        "rag_retrieved_evidence": rag_result["retrieved_evidence"],
        "rag_context": rag_result["context"],

        "llm_method": "Ollama with Qwen2.5 1.5B",
        "llm_analysis": None,
        "llm_analysis_status": "Not requested"
    }

    report["verified_investigation"] = (
        build_verified_investigation(report)
    )

    report["historical_retrieval"] = (
        build_historical_retrieval(report)
    )

    return add_llm_recommendations(report, include_llm)


def collect_investigation_data(scenario, include_llm=False):
    """
    Generate a simulated incident and investigate its logs.

    Valid structured logs use the shared investigation pipeline.
    Legacy or empty logs use the compatibility pipeline.
    """

    if scenario not in FAILURE_SCENARIOS:
        raise ValueError(f"Invalid scenario: {scenario}")

    # Step 1: Generate the simulated incident.
    simulation = simulate_failure(scenario)
    save_simulation(simulation)

    log_file = "data/simulations/simulated_incident.log"

    # Step 2: Read simulated logs.
    logs = read_logs(log_file)

    # Step 3: Check whether structured entries are available.
    preprocessing_result = preprocess_logs(logs)

    if preprocessing_result["valid_logs_count"] > 0:
        return collect_investigation_from_logs(
            raw_logs=logs,
            incident_file=log_file,
            scenario=scenario,
            include_llm=include_llm
        )

    # Step 4: Preserve legacy behaviour for older or empty logs.
    return collect_legacy_investigation(
        logs=logs,
        incident_file=log_file,
        scenario=scenario,
        include_llm=include_llm
    )


def save_investigation_report(report, output_file):
    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)


def display_investigation_report(report):
    print("\nAUTOMATED INCIDENT INVESTIGATION")
    print("================================")
    print("Selected scenario:", report["scenario"])

    print("\nVERIFIED INVESTIGATION")
    print("======================")
    print(json.dumps(report["verified_investigation"], indent=4))

    print("\nHISTORICAL RETRIEVAL")
    print("===================")
    print(json.dumps(report["historical_retrieval"], indent=4))

    if report["llm_analysis"]:
        print("\nAI-GENERATED SUGGESTIONS (UNVERIFIED)")
        print("====================================")
        print(report["llm_analysis"])


def run_investigation(scenario, include_llm=False):
    if scenario not in FAILURE_SCENARIOS:
        print("\nInvalid scenario:", scenario)
        print("Choose from:", ", ".join(FAILURE_SCENARIOS.keys()))
        return None

    try:
        report = collect_investigation_data(
            scenario,
            include_llm=include_llm
        )

        output_file = "data/simulations/investigation_report.json"

        save_investigation_report(report, output_file)
        display_investigation_report(report)

        print("\nInvestigation report saved:", output_file)
        return report

    except FileNotFoundError as error:
        print("\nError: Required log file was not found.")
        print("Details:", error)

    except OSError as error:
        print("\nFile operation failed.")
        print("Details:", error)

    except ValueError as error:
        print("\nInvalid investigation input.")
        print("Details:", error)

    return None


if __name__ == "__main__":
    print("\nAVAILABLE FAILURE SCENARIOS")

    for scenario_name in FAILURE_SCENARIOS:
        print("-", scenario_name)

    selected_scenario = input(
        "\nEnter a scenario: "
    ).strip().lower()

    run_investigation(
        selected_scenario,
        include_llm=True
    )
