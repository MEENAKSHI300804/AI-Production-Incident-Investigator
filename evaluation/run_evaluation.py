
import json

from evaluation.evaluator import evaluate_investigation


def run_evaluation():

    investigation_file = (
        "data/simulations/investigation_report.json"
    )

    ground_truth_file = (
        "data/simulations/ground_truth.json"
    )

    # STEP 1: Evaluate the investigation
    result = evaluate_investigation(
        investigation_file,
        ground_truth_file
    )

    # STEP 2: Display evaluation result
    print("\nINVESTIGATION EVALUATION")
    print("========================")

    print(json.dumps(result, indent=4))

    # STEP 3: Save evaluation result
    output_file = (
        "data/simulations/evaluation_report.json"
    )

    with open(output_file, "w") as file:
        json.dump(result, file, indent=4)

    print("\nEvaluation report saved:", output_file)


if __name__ == "__main__":
    run_evaluation()
