
import pytest

from src.simulator.failure_simulator import (
    simulate_failure,
    FAILURE_SCENARIOS
)


def test_database_failure():
    result = simulate_failure("database")

    assert result["scenario"] == "database"
    assert result["ground_truth"] == "Database Connection Failure"
    assert len(result["logs"]) == 10


def test_payment_failure():
    result = simulate_failure("payment")

    assert result["scenario"] == "payment"
    assert result["ground_truth"] == "Payment Gateway Failure"
    assert len(result["logs"]) == 8


def test_api_failure():
    result = simulate_failure("api")

    assert result["scenario"] == "api"
    assert result["ground_truth"] == "API Service Failure"
    assert len(result["logs"]) == 8


def test_order_failure():
    result = simulate_failure("order")

    assert result["scenario"] == "order"
    assert result["ground_truth"] == "Order Processing Failure"
    assert len(result["logs"]) == 8


def test_invalid_scenario():
    with pytest.raises(ValueError):
        simulate_failure("unknown")


def test_all_scenarios_available():
    assert set(FAILURE_SCENARIOS.keys()) == {
        "database",
        "payment",
        "api",
        "order"
    }


def test_logs_contain_different_severity_levels():
    result = simulate_failure("database")

    logs = result["logs"]

    assert any(" INFO " in log for log in logs)
    assert any(" WARNING " in log for log in logs)
    assert any(" ERROR " in log for log in logs)


def test_logs_contain_unrelated_error():
    result = simulate_failure("database")

    logs = result["logs"]

    assert any(
        "Cache refresh failed" in log
        for log in logs
    )
