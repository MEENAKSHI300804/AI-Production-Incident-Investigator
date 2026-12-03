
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

    # STEP 3: Extract prediction and actual failure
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


def calculate_classification_metrics(
    scenario_results,
    class_labels
):
    """
    Calculate multiclass classification metrics.

    Rows in the confusion matrix represent actual classes.
    Columns represent predicted classes.

    Predictions such as Unknown and Ambiguous are included
    as additional columns when they occur.
    """

    if not scenario_results:
        raise ValueError(
            "Cannot calculate metrics without scenario results."
        )

    # Include unexpected predictions such as Unknown or Ambiguous.
    predicted_labels = list(class_labels)

    for result in scenario_results:
        prediction = result["predicted_failure"]

        if prediction not in predicted_labels:
            predicted_labels.append(prediction)

    # Initialise confusion matrix.
    confusion_matrix = {
        actual: {
            predicted: 0
            for predicted in predicted_labels
        }
        for actual in class_labels
    }

    # Fill confusion matrix.
    for result in scenario_results:
        actual = result["actual_failure"]
        predicted = result["predicted_failure"]

        if actual not in confusion_matrix:
            raise ValueError(
                f"Unexpected actual class: {actual}"
            )

        confusion_matrix[actual][predicted] += 1

    total_predictions = len(scenario_results)

    correct_predictions = sum(
        confusion_matrix[label].get(label, 0)
        for label in class_labels
    )

    accuracy_percentage = round(
        (correct_predictions / total_predictions) * 100,
        2
    )

    per_class_metrics = {}

    precision_values = []
    recall_values = []
    f1_values = []

    # Calculate one-vs-rest metrics for every known class.
    for label in class_labels:

        true_positive = confusion_matrix[label].get(
            label, 0
        )

        false_positive = sum(
            confusion_matrix[actual].get(label, 0)
            for actual in class_labels
            if actual != label
        )

        false_negative = sum(
            confusion_matrix[label].values()
        ) - true_positive

        true_negative = (
            total_predictions
            - true_positive
            - false_positive
            - false_negative
        )

        precision_denominator = (
            true_positive + false_positive
        )

        recall_denominator = (
            true_positive + false_negative
        )

        if precision_denominator == 0:
            precision = 0
        else:
            precision = (
                true_positive / precision_denominator
            )

        if recall_denominator == 0:
            recall = 0
        else:
            recall = (
                true_positive / recall_denominator
            )

        if precision + recall == 0:
            f1_score = 0
        else:
            f1_score = (
                2 * precision * recall
                / (precision + recall)
            )

        per_class_metrics[label] = {
            "true_positive": true_positive,
            "false_positive": false_positive,
            "false_negative": false_negative,
            "true_negative": true_negative,
            "support": sum(
                confusion_matrix[label].values()
            ),
            "precision_percentage": round(
                precision * 100, 2
            ),
            "recall_percentage": round(
                recall * 100, 2
            ),
            "f1_score_percentage": round(
                f1_score * 100, 2
            )
        }

        precision_values.append(precision)
        recall_values.append(recall)
        f1_values.append(f1_score)

    # Macro average gives equal weight to each known class.
    number_of_classes = len(class_labels)

    macro_precision = (
        sum(precision_values) / number_of_classes
    )

    macro_recall = (
        sum(recall_values) / number_of_classes
    )

    macro_f1 = (
        sum(f1_values) / number_of_classes
    )

    return {
        "total_predictions": total_predictions,
        "accuracy_percentage": accuracy_percentage,
        "confusion_matrix": {
            "actual_labels": class_labels,
            "predicted_labels": predicted_labels,
            "matrix": confusion_matrix
        },
        "per_class_metrics": per_class_metrics,
        "macro_average": {
            "precision_percentage": round(
                macro_precision * 100, 2
            ),
            "recall_percentage": round(
                macro_recall * 100, 2
            ),
            "f1_score_percentage": round(
                macro_f1 * 100, 2
            )
        }
    }
