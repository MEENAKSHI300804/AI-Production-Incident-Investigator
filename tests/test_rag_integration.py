
from src.analysis import run_simulated_investigation as investigation


def test_investigation_report_includes_rag_results(monkeypatch):

    # Mock simulation and log reading
    monkeypatch.setattr(
        investigation,
        "simulate_failure",
        lambda scenario: {"scenario": scenario}
    )

    monkeypatch.setattr(
        investigation,
        "save_simulation",
        lambda simulation: None
    )

    monkeypatch.setattr(
        investigation,
        "read_logs",
        lambda file_path: ["Database connection timeout"]
    )

    monkeypatch.setattr(
        investigation,
        "extract_errors",
        lambda logs: logs
    )

    monkeypatch.setattr(
        investigation,
        "count_errors",
        lambda errors: {"Database connection timeout": 1}
    )

    monkeypatch.setattr(
        investigation,
        "generate_incident_report",
        lambda logs, errors, counts: {
            "most_frequent_error": "Database connection timeout"
        }
    )

    monkeypatch.setattr(
        investigation,
        "detect_repeated_errors",
        lambda errors: {}
    )

    monkeypatch.setattr(
        investigation,
        "detect_errors_close_in_time",
        lambda errors, time_window: []
    )

    # Mock rule-based diagnosis
    monkeypatch.setattr(
        investigation,
        "diagnose_root_cause",
        lambda errors: {
            "predicted_failure": "Database Connection Failure",
            "scores": {"Database Connection Failure": 1},
            "unique_evidence_scores": {
                "Database Connection Failure": 1
            },
            "evidence": {
                "Database Connection Failure": errors
            },
            "confidence_percentage": 50,
            "confidence_level": "Low",
            "diagnosis_note": "Test diagnosis"
        }
    )

    # Mock RAG retrieval
    monkeypatch.setattr(
        investigation,
        "build_rag_context",
        lambda query_text, n_results: {
            "query": query_text,
            "retrieved_count": 1,
            "retrieved_evidence": [
                {
                    "log": "Database connection refused",
                    "distance": 0.31,
                    "metadata": {"source": "database.log"}
                }
            ],
            "context": "Retrieved database evidence"
        }
    )

    # Execute investigation
    report = investigation.collect_investigation_data(
        "database"
    )

    # Verify rule-based diagnosis
    assert report["predicted_root_cause"] == (
        "Database Connection Failure"
    )

    assert report["confidence_percentage"] == 50

    # Verify RAG results
    assert report["rag_query"] == "Database connection timeout"
    assert report["rag_retrieved_count"] == 1

    assert report["rag_retrieved_evidence"][0]["log"] == (
        "Database connection refused"
    )

    assert report["rag_context"] == (
        "Retrieved database evidence"
    )


def test_rag_uses_fallback_query_when_no_frequent_error(
    monkeypatch
):

    monkeypatch.setattr(
        investigation,
        "simulate_failure",
        lambda scenario: {"scenario": scenario}
    )

    monkeypatch.setattr(
        investigation,
        "save_simulation",
        lambda simulation: None
    )

    monkeypatch.setattr(
        investigation,
        "read_logs",
        lambda file_path: []
    )

    monkeypatch.setattr(
        investigation,
        "extract_errors",
        lambda logs: []
    )

    monkeypatch.setattr(
        investigation,
        "count_errors",
        lambda errors: {}
    )

    monkeypatch.setattr(
        investigation,
        "generate_incident_report",
        lambda logs, errors, counts: {
            "most_frequent_error": None
        }
    )

    monkeypatch.setattr(
        investigation,
        "detect_repeated_errors",
        lambda errors: {}
    )

    monkeypatch.setattr(
        investigation,
        "detect_errors_close_in_time",
        lambda errors, time_window: []
    )

    monkeypatch.setattr(
        investigation,
        "diagnose_root_cause",
        lambda errors: {
            "predicted_failure": "Unknown",
            "scores": {},
            "unique_evidence_scores": {},
            "evidence": {},
            "confidence_percentage": 0,
            "confidence_level": "Low",
            "diagnosis_note": "No evidence found"
        }
    )

    captured_queries = []

    def mock_rag(query_text, n_results):
        captured_queries.append(query_text)

        return {
            "query": query_text,
            "retrieved_count": 0,
            "retrieved_evidence": [],
            "context": "No relevant historical logs were found."
        }

    monkeypatch.setattr(
        investigation,
        "build_rag_context",
        mock_rag
    )

    report = investigation.collect_investigation_data(
        "database"
    )

    assert captured_queries == [
        "Production incident in database scenario"
    ]

    assert report["rag_retrieved_count"] == 0
    assert report["predicted_root_cause"] == "Unknown"
