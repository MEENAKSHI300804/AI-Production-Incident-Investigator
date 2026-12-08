
import pytest

from unittest.mock import patch

from src.llm.incident_investigator import (
    build_incident_prompt,
    investigate_incident
)


@pytest.fixture
def sample_report():
    return {
        "rag_query": "Database connection timeout",
        "predicted_root_cause": "Database Connection Failure",
        "confidence_percentage": 67,
        "supporting_evidence": {
            "Database Connection Failure": [
                "2026-12-08 20:09:14 ERROR Database connection timeout",
                "2026-12-08 20:09:24 ERROR Database connection refused"
            ],
            "Order Processing Failure": [
                "2026-12-08 20:09:39 ERROR Order creation failed"
            ]
        },
        "rag_retrieved_evidence": [
            {
                "log": "Database connection timeout",
                "cosine_distance": -0.0000001,
                "metadata": {"source": "day12_demo"}
            },
            {
                "log": "Database connection refused",
                "cosine_distance": 0.3104,
                "metadata": {"source": "day12_demo"}
            }
        ]
    }


def test_investigate_incident_generates_response(sample_report):

    expected_response = (
        "The evidence suggests a database connectivity issue."
    )

    with patch(
        "src.llm.incident_investigator.generate_response",
        return_value=expected_response
    ) as mock_generate:

        result = investigate_incident(sample_report)

        assert result == expected_response

        mock_generate.assert_called_once()

        prompt = mock_generate.call_args[0][0]

        assert "POSSIBLE TECHNICAL HYPOTHESES" in prompt
        assert "RECOMMENDED INVESTIGATION STEPS" in prompt
        assert "MISSING EVIDENCE" in prompt
        assert "Database connection timeout" in prompt
        assert "Database Connection Failure" in prompt
        assert "67%" in prompt

        # Current incident timestamps must not be sent to the LLM.
        assert "2026-12-08 20:09:14" not in prompt
        assert "CURRENT INCIDENT LOG EVIDENCE" not in prompt


def test_investigate_incident_rejects_invalid_report():

    with pytest.raises(
        ValueError,
        match="Investigation report must be a dictionary"
    ):
        investigate_incident("invalid report")


def test_investigate_incident_rejects_missing_query():

    report = {
        "predicted_root_cause": "Database Connection Failure",
        "confidence_percentage": 67,
        "rag_retrieved_evidence": []
    }

    with pytest.raises(
        ValueError,
        match="Incident query is missing"
    ):
        investigate_incident(report)


def test_investigate_incident_rejects_missing_root_cause():

    report = {
        "rag_query": "Database timeout",
        "confidence_percentage": 67,
        "rag_retrieved_evidence": []
    }

    with pytest.raises(
        ValueError,
        match="Predicted root cause is missing"
    ):
        investigate_incident(report)


def test_investigate_incident_rejects_missing_confidence():

    report = {
        "rag_query": "Database timeout",
        "predicted_root_cause": "Database Connection Failure",
        "rag_retrieved_evidence": []
    }

    with pytest.raises(
        ValueError,
        match="Confidence percentage is missing"
    ):
        investigate_incident(report)
