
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

from src.analysis.error_pattern_detector import (
    detect_repeated_errors,
    detect_errors_close_in_time
)

from src.analysis.root_cause_detector import (
    diagnose_root_cause
)

from src.retrieval.rag_pipeline import (
    build_rag_context
)

from src.llm.incident_investigator import (
    investigate_incident
)


def build_verified_investigation(report):
    """
    Build a factual investigation report using Python.

    These fields are generated from the current incident
    analysis and are not written by the LLM.
    """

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
    """
    Preserve historical RAG results separately.
    """

    return {
        "method": report["rag_method"],
        "query": report["rag_query"],
        "retrieved_count": report["rag_retrieved_count"],
        "retrieved_evidence": report["rag_retrieved_evidence"]
    }


def collect_investigation_data(scenario, include_llm=False):

    # Step 1: Generate a simulated incident
    simulation = simulate_failure(scenario)

    save_simulation(simulation)

    log_file = "data/simulations/simulated_incident.log"

    # Step 2: Read and analyze logs
    logs = read_logs(log_file)

    error_logs = extract_errors(logs)

    error_count = count_errors(error_logs)

    incident_report = generate_incident_report(
        logs,
        error_logs,
        error_count
    )

    # Step 3: Detect error patterns
    repeated_errors = detect_repeated_errors(error_logs)

    time_patterns = detect_errors_close_in_time(
        error_logs,
        time_window=10
    )

    # Step 4: Perform rule-based root-cause diagnosis
    diagnosis = diagnose_root_cause(error_logs)

    # Step 5: Prepare semantic retrieval query
    most_frequent_error = incident_report[
        "most_frequent_error"
    ]

    if most_frequent_error:
        rag_query = str(most_frequent_error)
    else:
        rag_query = (
            f"Production incident in {scenario} scenario"
        )

    # Step 6: Retrieve historical evidence
    rag_result = build_rag_context(
        query_text=rag_query,
        n_results=3
    )

    # Step 7: Build the investigation report
    investigation_report = {
        "scenario": scenario,
        "incident_file": log_file,
        "total_logs": len(logs),
        "total_errors": len(error_logs),

        "error_frequency": error_count,
        "most_frequent_error": most_frequent_error,

        "repeated_errors": repeated_errors,
        "time_based_patterns": time_patterns,

        "predicted_root_cause": diagnosis[
            "predicted_failure"
        ],

        "diagnosis_method": "Rule-based",

        "diagnosis_scores": diagnosis["scores"],

        "unique_evidence_scores": diagnosis[
            "unique_evidence_scores"
        ],

        "supporting_evidence": diagnosis["evidence"],

        "confidence_percentage": diagnosis[
            "confidence_percentage"
        ],

        "confidence_level": diagnosis[
            "confidence_level"
        ],

        "investigation_note": diagnosis["diagnosis_note"],

        "rag_method": (
            "Semantic retrieval using Sentence Transformers "
            "and ChromaDB"
        ),

        "rag_query": rag_result["query"],

        "rag_retrieved_count": rag_result[
            "retrieved_count"
        ],

        "rag_retrieved_evidence": rag_result[
            "retrieved_evidence"
        ],

        "rag_context": rag_result["context"],

        "llm_method": "Ollama with Qwen2.5 1.5B",

        "llm_analysis": None,
        "llm_analysis_status": "Not requested"
    }

    # Step 8: Build deterministic factual sections
    investigation_report["verified_investigation"] = (
        build_verified_investigation(investigation_report)
    )

    investigation_report["historical_retrieval"] = (
        build_historical_retrieval(investigation_report)
    )

    # Step 9: Ask the LLM for advisory recommendations
    if include_llm:

        print("\nGenerating AI recommendations using Qwen...")

        try:

            llm_result = investigate_incident(
                investigation_report
            )

            investigation_report["llm_analysis"] = llm_result

            investigation_report[
                "llm_analysis_status"
            ] = "Completed - AI suggestions are unverified"

        except (RuntimeError, ValueError) as error:

            investigation_report[
                "llm_analysis_status"
            ] = f"Failed: {error}"

            print("\nLLM investigation could not be completed.")
            print("Details:", error)

    return investigation_report


def save_investigation_report(report, output_file):

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)


def display_investigation_report(report):

    print("\nAUTOMATED INCIDENT INVESTIGATION")
    print("================================")

    print("Selected scenario:", report["scenario"])

    print("\nVERIFIED INVESTIGATION")
    print("======================")

    print(
        json.dumps(
            report["verified_investigation"],
            indent=4
        )
    )

    print("\nHISTORICAL RETRIEVAL")
    print("===================")

    print(
        json.dumps(
            report["historical_retrieval"],
            indent=4
        )
    )

    if report["llm_analysis"]:

        print("\nAI-GENERATED SUGGESTIONS (UNVERIFIED)")
        print("====================================")

        print(report["llm_analysis"])


def run_investigation(scenario, include_llm=False):

    if scenario not in FAILURE_SCENARIOS:

        print("\nInvalid scenario:", scenario)

        print(
            "Choose from:",
            ", ".join(FAILURE_SCENARIOS.keys())
        )

        return None

    try:

        report = collect_investigation_data(
            scenario,
            include_llm=include_llm
        )

        output_file = (
            "data/simulations/investigation_report.json"
        )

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
