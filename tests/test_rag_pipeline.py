
import pytest

from src.retrieval import rag_pipeline


def test_build_rag_context_successfully(monkeypatch):

    mock_results = [
        {
            "log": "Database connection timeout",
            "distance": 0.43,
            "metadata": {"source": "database.log"}
        },
        {
            "log": "Database connection refused",
            "distance": 0.60,
            "metadata": {"source": "database.log"}
        }
    ]

    def mock_search(query_text, n_results):
        return mock_results

    monkeypatch.setattr(
        rag_pipeline,
        "search_similar_logs",
        mock_search
    )

    result = rag_pipeline.build_rag_context(
        "Database request is taking too long",
        n_results=2
    )

    assert result["retrieved_count"] == 2
    assert len(result["retrieved_evidence"]) == 2
    assert "Database connection timeout" in result["context"]
    assert "Database connection refused" in result["context"]


def test_empty_query_raises_error():

    with pytest.raises(ValueError):
        rag_pipeline.build_rag_context("")


def test_no_retrieved_logs(monkeypatch):

    def mock_search(query_text, n_results):
        return []

    monkeypatch.setattr(
        rag_pipeline,
        "search_similar_logs",
        mock_search
    )

    result = rag_pipeline.build_rag_context(
        "Unknown production failure"
    )

    assert result["retrieved_count"] == 0
    assert result["retrieved_evidence"] == []
    assert "No relevant historical logs were found." in result["context"]


def test_context_contains_incident_query(monkeypatch):

    def mock_search(query_text, n_results):
        return []

    monkeypatch.setattr(
        rag_pipeline,
        "search_similar_logs",
        mock_search
    )

    result = rag_pipeline.build_rag_context(
        "Payment gateway failure"
    )

    assert "Payment gateway failure" in result["context"]
