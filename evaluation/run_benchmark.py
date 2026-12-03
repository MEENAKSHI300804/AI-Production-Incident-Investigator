
import json

from src.simulator.failure_simulator import FAILURE_SCENARIOS
from src.analysis.run_simulated_investigation import run_investigation

from evaluation.evaluator import (
    evaluate_investigation,
    calculate_classification_metrics
)


def run_benchmark():

    investigation_file = (
        "data/simulations/investigation_report.json"
    )

    ground_truth_file = (
        "data/simulations/ground_truth.json"
    )

    benchmark_results = []

    total_scenarios = len(FAILURE_SCENARIOS)

    # Get the expected failure categories.
    class_labels = [
        scenario_data["ground_truth"]
        for scenario_data in FAILURE_SCENARIOS.values()
    ]

    # Test every available failure scenario.
    for scenario in FAILURE_SCENARIOS:

        print("\n\nTESTING SCENARIO:", scenario.upper())

        # STEP 1: Run the investigation.
        investigation_report = run_investigation(
            scenario
        )

        if investigation_report is None:
            raise RuntimeError(
                f"Investigation failed for scenario: {scenario}"
            )

        # STEP 2: Evaluate its prediction.
        result = evaluate_investigation(
            investigation_file,
            ground_truth_file
        )

        result["scenario"] = scenario

        benchmark_results.append(result)

        print("\nSCENARIO EVALUATION")
        print(json.dumps(result, indent=4))

    # STEP 3: Calculate multiclass metrics.
    metrics = calculate_classification_metrics(
        benchmark_results,
        class_labels
    )

    correct_predictions = sum(
        result["is_correct"]
        for result in benchmark_results
    )

    incorrect_predictions = (
        total_scenarios - correct_predictions
    )

    # STEP 4: Create final benchmark report.
    benchmark_report = {
        "total_scenarios": total_scenarios,
        "correct_predictions": correct_predictions,
        "incorrect_predictions": incorrect_predictions,
        "accuracy_percentage": metrics[
            "accuracy_percentage"
        ],
        "confusion_matrix": metrics[
            "confusion_matrix"
        ],
        "per_class_metrics": metrics[
            "per_class_metrics"
        ],
        "macro_average": metrics[
            "macro_average"
        ],
        "scenario_results": benchmark_results
    }

    # STEP 5: Display final results.
    print("\n\nFINAL BENCHMARK RESULTS")
    print("=======================")

    print(json.dumps(benchmark_report, indent=4))

    # STEP 6: Save benchmark report.
    output_file = (
        "data/simulations/benchmark_report.json"
    )

    with open(output_file, "w") as file:
        json.dump(benchmark_report, file, indent=4)

    print("\nBenchmark report saved:", output_file)


if __name__ == "__main__":
    run_benchmark()
