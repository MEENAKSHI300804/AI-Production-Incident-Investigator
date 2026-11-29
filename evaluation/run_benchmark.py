
import json

from src.simulator.failure_simulator import FAILURE_SCENARIOS
from src.analysis.run_simulated_investigation import run_investigation
from evaluation.evaluator import evaluate_investigation


def run_benchmark():

    investigation_file = (
        "data/simulations/investigation_report.json"
    )

    ground_truth_file = (
        "data/simulations/ground_truth.json"
    )

    benchmark_results = []

    correct_predictions = 0

    total_scenarios = len(FAILURE_SCENARIOS)

    # Test every available failure scenario
    for scenario in FAILURE_SCENARIOS:

        print("\n\nTESTING SCENARIO:", scenario.upper())

        # STEP 1: Run the investigation
        run_investigation(scenario)

        # STEP 2: Evaluate its prediction
        result = evaluate_investigation(
            investigation_file,
            ground_truth_file
        )

        # STEP 3: Count correct predictions
        if result["is_correct"]:
            correct_predictions += 1

        result["scenario"] = scenario

        benchmark_results.append(result)

        print("\nSCENARIO EVALUATION")
        print(json.dumps(result, indent=4))

    # STEP 4: Calculate accuracy
    accuracy = (
        correct_predictions / total_scenarios
    ) * 100

    # STEP 5: Create final benchmark report
    benchmark_report = {
        "total_scenarios": total_scenarios,
        "correct_predictions": correct_predictions,
        "incorrect_predictions": (
            total_scenarios - correct_predictions
        ),
        "accuracy_percentage": accuracy,
        "scenario_results": benchmark_results
    }

    # STEP 6: Display final results
    print("\n\nFINAL BENCHMARK RESULTS")
    print("=======================")

    print(json.dumps(benchmark_report, indent=4))

    # STEP 7: Save benchmark report
    output_file = (
        "data/simulations/benchmark_report.json"
    )

    with open(output_file, "w") as file:
        json.dump(benchmark_report, file, indent=4)

    print("\nBenchmark report saved:", output_file)


if __name__ == "__main__":
    run_benchmark()
