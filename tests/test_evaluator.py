
import pytest

from evaluation.evaluator import (
    calculate_classification_metrics
)


def test_perfect_classification_metrics():

    results = [
        {
            "actual_failure": "Database Failure",
            "predicted_failure": "Database Failure"
        },
        {
            "actual_failure": "Payment Failure",
            "predicted_failure": "Payment Failure"
        }
    ]

    labels = [
        "Database Failure",
        "Payment Failure"
    ]

    metrics = calculate_classification_metrics(
        results,
        labels
    )

    assert metrics["accuracy_percentage"] == 100.0

    assert (
        metrics["macro_average"]["precision_percentage"]
        == 100.0
    )

    assert (
        metrics["macro_average"]["recall_percentage"]
        == 100.0
    )

    assert (
        metrics["macro_average"]["f1_score_percentage"]
        == 100.0
    )


def test_incorrect_prediction_is_counted():

    results = [
        {
            "actual_failure": "Database Failure",
            "predicted_failure": "Payment Failure"
        },
        {
            "actual_failure": "Payment Failure",
            "predicted_failure": "Payment Failure"
        }
    ]

    labels = [
        "Database Failure",
        "Payment Failure"
    ]

    metrics = calculate_classification_metrics(
        results,
        labels
    )

    assert metrics["accuracy_percentage"] == 50.0

    database_metrics = metrics[
        "per_class_metrics"
    ]["Database Failure"]

    assert database_metrics["false_negative"] == 1
    assert database_metrics["true_positive"] == 0

    payment_metrics = metrics[
        "per_class_metrics"
    ]["Payment Failure"]

    assert payment_metrics["true_positive"] == 1
    assert payment_metrics["false_positive"] == 1


def test_unknown_prediction_is_counted():

    results = [
        {
            "actual_failure": "Database Failure",
            "predicted_failure": "Unknown"
        }
    ]

    labels = [
        "Database Failure",
        "Payment Failure"
    ]

    metrics = calculate_classification_metrics(
        results,
        labels
    )

    assert metrics["accuracy_percentage"] == 0.0

    database_metrics = metrics[
        "per_class_metrics"
    ]["Database Failure"]

    assert database_metrics["false_negative"] == 1
    assert database_metrics["recall_percentage"] == 0.0

    assert (
        "Unknown"
        in metrics["confusion_matrix"]["predicted_labels"]
    )


def test_empty_results_raise_error():

    with pytest.raises(ValueError):
        calculate_classification_metrics(
            [],
            ["Database Failure"]
        )
