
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


def run_investigation(scenario):

    # STEP 1: Generate a production failure
    simulation = simulate_failure(scenario)

    save_simulation(simulation)

    print("\nAUTOMATED INCIDENT INVESTIGATION")
    print("================================")

    print("Selected scenario:", scenario)

    # STEP 2: Read generated logs
    log_file = "data/simulations/simulated_incident.log"

    logs = read_logs(log_file)

    # STEP 3: Extract errors
    error_logs = extract_errors(logs)

    # STEP 4: Count errors
    error_count = count_errors(error_logs)

    # STEP 5: Generate incident report
    incident_report = generate_incident_report(
        logs,
        error_logs,
        error_count
    )

    # STEP 6: Detect repeated errors
    repeated_errors = detect_repeated_errors(error_logs)

    # STEP 7: Detect time-based patterns
    time_patterns = detect_errors_close_in_time(
        error_logs,
        time_window=10
    )

    # STEP 8: Predict root cause
    diagnosis = diagnose_root_cause(error_logs)

    # STEP 9: Combine investigation findings
    investigation_report = {
        "scenario": scenario,
        "incident_file": log_file,
        "total_logs": len(logs),
        "total_errors": len(error_logs),
        "error_frequency": error_count,
        "most_frequent_error": incident_report[
            "most_frequent_error"
        ],
        "repeated_errors": repeated_errors,
        "time_based_patterns": time_patterns,

        "predicted_root_cause": diagnosis[
            "predicted_failure"
        ],

        "diagnosis_method": "Rule-based",

        "diagnosis_scores": diagnosis["scores"],

        "supporting_evidence": diagnosis["evidence"],

        "investigation_note": diagnosis["diagnosis_note"]
    }

    # STEP 10: Save investigation report
    output_file = (
        "data/simulations/investigation_report.json"
    )

    with open(output_file, "w") as file:
        json.dump(investigation_report, file, indent=4)

    print("\nINVESTIGATION SUMMARY")
    print("=====================")

    print(json.dumps(investigation_report, indent=4))

    print("\nInvestigation report saved:", output_file)


if __name__ == "__main__":

    print("\nAVAILABLE FAILURE SCENARIOS")

    for scenario_name in FAILURE_SCENARIOS:
        print("-", scenario_name)

    selected_scenario = input(
        "\nEnter a scenario: "
    ).strip().lower()

    if selected_scenario in FAILURE_SCENARIOS:
        run_investigation(selected_scenario)

    else:
        print("\nInvalid scenario!")
        print("Please choose a valid scenario.")


