
from src.analysis.root_cause_detector import diagnose_root_cause


def test_database_diagnosis():

    logs = [
        "ERROR Database connection timeout",
        "ERROR Database connection refused",
        "ERROR Payment processing failed",
        "ERROR Order creation failed"
    ]

    result = diagnose_root_cause(logs)

    assert result["predicted_failure"] == (
        "Database Connection Failure"
    )


def test_payment_diagnosis():

    logs = [
        "WARNING Payment gateway response delayed",
        "ERROR Payment gateway timeout",
        "ERROR Payment transaction failed",
        "ERROR Payment service unavailable"
    ]

    result = diagnose_root_cause(logs)

    assert result["predicted_failure"] == (
        "Payment Gateway Failure"
    )


def test_api_diagnosis():

    logs = [
        "WARNING API response time increased",
        "ERROR API request timeout",
        "ERROR Service unavailable",
        "ERROR API internal server error"
    ]

    result = diagnose_root_cause(logs)

    assert result["predicted_failure"] == (
        "API Service Failure"
    )


def test_order_diagnosis():

    logs = [
        "WARNING Order processing delayed",
        "ERROR Order validation failed",
        "ERROR Order creation failed",
        "ERROR Order processing service unavailable"
    ]

    result = diagnose_root_cause(logs)

    assert result["predicted_failure"] == (
        "Order Processing Failure"
    )


def test_unknown_failure():

    logs = [
        "ERROR Something unexpected happened"
    ]

    result = diagnose_root_cause(logs)

    assert result["predicted_failure"] == "Unknown"


def test_empty_logs():

    result = diagnose_root_cause([])

    assert result["predicted_failure"] == "Unknown"


def test_order_failure_not_misclassified_as_api():

    logs = [
        "ERROR Order validation failed",
        "ERROR Order creation failed",
        "ERROR Order processing service unavailable"
    ]

    result = diagnose_root_cause(logs)

    assert result["predicted_failure"] == (
        "Order Processing Failure"
    )

    assert result["scores"]["API Service Failure"] == 0


def test_single_keyword_has_low_confidence():

    logs = [
        "ERROR Database connection timeout"
    ]

    result = diagnose_root_cause(logs)

    assert result["predicted_failure"] == "Unknown"
    assert result["confidence_level"] == "Low"


def test_equal_scores_are_ambiguous():

    logs = [
        "ERROR Database connection timeout",
        "ERROR Payment gateway timeout"
    ]

    result = diagnose_root_cause(logs)

    assert result["predicted_failure"] == "Ambiguous"
    assert result["confidence_level"] == "Low"


def test_confidence_fields_are_returned():

    logs = [
        "ERROR Database connection timeout",
        "ERROR Database connection refused"
    ]

    result = diagnose_root_cause(logs)

    assert "confidence_percentage" in result
    assert "confidence_level" in result
    assert "diagnosis_note" in result


def test_duplicate_logs_do_not_increase_unique_evidence():

    logs = [
        "ERROR Database connection timeout",
        "ERROR Database connection timeout"
    ]

    result = diagnose_root_cause(logs)

    assert result["scores"]["Database Connection Failure"] == 2

    assert (
        result["unique_evidence_scores"]["Database Connection Failure"]
        == 1
    )

    assert result["predicted_failure"] == "Unknown"
    assert result["confidence_percentage"] == 50
    assert result["confidence_level"] == "Low"


def test_timestamped_duplicate_logs_are_recognised():

    logs = [
        "2026-12-02 19:40:10 ERROR Database connection timeout",
        "2026-12-02 19:40:15 ERROR Database connection timeout"
    ]

    result = diagnose_root_cause(logs)

    assert result["scores"]["Database Connection Failure"] == 2

    assert (
        result["unique_evidence_scores"]["Database Connection Failure"]
        == 1
    )

    assert result["predicted_failure"] == "Unknown"


def test_distinct_database_errors_count_as_unique_evidence():

    logs = [
        "ERROR Database connection timeout",
        "ERROR Database connection refused"
    ]

    result = diagnose_root_cause(logs)

    assert (
        result["unique_evidence_scores"]["Database Connection Failure"]
        == 2
    )

    assert result["predicted_failure"] == (
        "Database Connection Failure"
    )
