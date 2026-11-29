
import json


def evaluate_investigation(
    investigation_report_file,
    ground_truth_file
):

    # STEP 1: Read the investigation report
    with open(investigation_report_file, "r") as file:
        investigation_report = json.load(file)

    # STEP 2: Read the actual ground truth separately
    with open(ground_truth_file, "r") as file:
        ground_truth = json.load(file)

    # STEP 3: Extract the prediction and actual failure
    predicted_failure = investigation_report[
        "predicted_root_cause"
    ]

    actual_failure = ground_truth["actual_failure"]

    # STEP 4: Compare both values
    is_correct = predicted_failure == actual_failure

    # STEP 5: Generate evaluation result
    result = {
        "predicted_failure": predicted_failure,
        "actual_failure": actual_failure,
        "is_correct": is_correct,
        "evaluation_status": (
            "Correct" if is_correct else "Incorrect"
        )
    }

    return result
