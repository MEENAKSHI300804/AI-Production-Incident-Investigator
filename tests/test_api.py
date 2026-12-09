
import pytest

from fastapi.testclient import TestClient

from src.api.main import app


client = TestClient(app)


# --------------------------------------------------
# Mock investigation report for upload tests
# --------------------------------------------------

MOCK_REPORT = {
    "total_logs": 2,
    "total_errors": 1,
    "predicted_root_cause": "Database Connection Failure",
    "confidence_percentage": 100,
    "confidence_level": "High",
    "llm_analysis_status": "Not requested"
}


# --------------------------------------------------
# Existing API tests
# --------------------------------------------------

def test_root_endpoint():
    """Check that the root endpoint confirms the API is running."""

    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": (
            "AI Production Incident Investigator API is running."
        ),
        "status": "healthy"
    }


def test_health_endpoint():
    """Check the API health endpoint."""

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "service": "incident-investigator-api"
    }


def test_investigate_endpoint_success(monkeypatch):
    """Check successful investigation using a mocked agent."""

    class MockIncidentAgent:

        def __init__(self, include_llm=True):
            self.include_llm = include_llm

        def run(self, scenario):
            return {
                "predicted_root_cause": "Database Connection Failure",
                "llm_analysis_status": (
                    "Not requested"
                    if not self.include_llm
                    else "Completed - AI suggestions are unverified"
                )
            }

    monkeypatch.setattr(
        "src.api.main.IncidentAgent",
        MockIncidentAgent
    )

    response = client.post(
        "/investigate",
        json={
            "scenario": "database",
            "include_llm": False
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "success"
    assert data["scenario"] == "database"

    assert (
        data["investigation_report"]["predicted_root_cause"]
        == "Database Connection Failure"
    )


def test_investigate_endpoint_invalid_scenario(monkeypatch):
    """Check that an invalid scenario returns HTTP 400."""

    class MockIncidentAgent:

        def __init__(self, include_llm=True):
            self.include_llm = include_llm

        def run(self, scenario):
            raise ValueError(
                "Invalid scenario 'invalid'. "
                "Available scenarios: database, payment, api, order"
            )

    monkeypatch.setattr(
        "src.api.main.IncidentAgent",
        MockIncidentAgent
    )

    response = client.post(
        "/investigate",
        json={
            "scenario": "invalid",
            "include_llm": False
        }
    )

    assert response.status_code == 400

    assert "Invalid scenario" in response.json()["detail"]


def test_investigate_endpoint_missing_scenario():
    """Check that a missing scenario returns HTTP 422."""

    response = client.post(
        "/investigate",
        json={
            "include_llm": False
        }
    )

    assert response.status_code == 422


# --------------------------------------------------
# Upload endpoint tests
# --------------------------------------------------

@pytest.mark.parametrize(
    "filename",
    [
        "production.log",
        "production.txt"
    ]
)
def test_upload_endpoint_success(monkeypatch, filename):
    """Check successful upload of both supported file formats."""

    captured_data = {}

    def mock_collect_investigation_from_logs(
        raw_logs,
        incident_file,
        scenario,
        include_llm
    ):
        captured_data["raw_logs"] = raw_logs
        captured_data["incident_file"] = incident_file
        captured_data["scenario"] = scenario
        captured_data["include_llm"] = include_llm

        return MOCK_REPORT

    monkeypatch.setattr(
        "src.api.main.collect_investigation_from_logs",
        mock_collect_investigation_from_logs
    )

    log_content = (
        "2026-12-09 10:00:00 ERROR Database connection timeout\n"
        "2026-12-09 10:00:05 INFO Application restarted\n"
    )

    response = client.post(
        "/investigate/upload",
        files={
            "file": (
                filename,
                log_content.encode("utf-8"),
                "text/plain"
            )
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "success"
    assert data["filename"] == filename
    assert data["investigation_type"] == "uploaded_logs"

    assert (
        data["investigation_report"]["predicted_root_cause"]
        == "Database Connection Failure"
    )

    assert captured_data["incident_file"] == filename
    assert captured_data["scenario"] == "uploaded"
    assert captured_data["include_llm"] is False
    assert len(captured_data["raw_logs"]) == 2


def test_upload_endpoint_with_llm_enabled(monkeypatch):
    """Check that the include_llm option reaches the pipeline."""

    captured_data = {}

    def mock_collect_investigation_from_logs(
        raw_logs,
        incident_file,
        scenario,
        include_llm
    ):
        captured_data["include_llm"] = include_llm
        return MOCK_REPORT

    monkeypatch.setattr(
        "src.api.main.collect_investigation_from_logs",
        mock_collect_investigation_from_logs
    )

    response = client.post(
        "/investigate/upload",
        params={"include_llm": "true"},
        files={
            "file": (
                "production.log",
                b"2026-12-09 10:00:00 ERROR Database timeout",
                "text/plain"
            )
        }
    )

    assert response.status_code == 200
    assert captured_data["include_llm"] is True


def test_upload_endpoint_rejects_invalid_extension():
    """Check that unsupported file extensions are rejected."""

    response = client.post(
        "/investigate/upload",
        files={
            "file": (
                "production.csv",
                b"some log content",
                "text/csv"
            )
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Only .log and .txt files are supported."
    )


def test_upload_endpoint_rejects_empty_file():
    """Check that an empty uploaded file is rejected."""

    response = client.post(
        "/investigate/upload",
        files={
            "file": (
                "empty.log",
                b"",
                "text/plain"
            )
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "The uploaded file is empty."
    )


def test_upload_endpoint_rejects_large_file():
    """Check that files larger than 5 MB are rejected."""

    large_content = b"A" * (5 * 1024 * 1024 + 1)

    response = client.post(
        "/investigate/upload",
        files={
            "file": (
                "large.log",
                large_content,
                "text/plain"
            )
        }
    )

    assert response.status_code == 413
    assert response.json()["detail"] == (
        "File size exceeds the 5 MB limit."
    )


def test_upload_endpoint_rejects_invalid_utf8():
    """Check that invalid UTF-8 file content is rejected."""

    invalid_content = b"\xff\xfe\xfa"

    response = client.post(
        "/investigate/upload",
        files={
            "file": (
                "invalid.log",
                invalid_content,
                "text/plain"
            )
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "File must contain valid UTF-8 text."
    )


def test_upload_endpoint_rejects_blank_file():
    """Check that a file containing only whitespace is rejected."""

    response = client.post(
        "/investigate/upload",
        files={
            "file": (
                "blank.log",
                b"   \n\n   \n",
                "text/plain"
            )
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "The uploaded file contains no log entries."
    )


def test_upload_endpoint_rejects_invalid_log_entries(monkeypatch):
    """Check that files with no valid log entries return HTTP 400."""

    def mock_collect_investigation_from_logs(
        raw_logs,
        incident_file,
        scenario,
        include_llm
    ):
        raise ValueError("No valid log entries found.")

    monkeypatch.setattr(
        "src.api.main.collect_investigation_from_logs",
        mock_collect_investigation_from_logs
    )

    response = client.post(
        "/investigate/upload",
        files={
            "file": (
                "invalid_logs.log",
                b"This is not a valid production log entry.",
                "text/plain"
            )
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "No valid log entries found."
    )

def test_investigate_endpoint_handles_unexpected_error(monkeypatch):
    """Unexpected investigation errors should return a safe HTTP 500."""

    class MockIncidentAgent:

        def __init__(self, include_llm=True):
            pass

        def run(self, scenario):
            raise RuntimeError("Sensitive internal database details")

    monkeypatch.setattr(
        "src.api.main.IncidentAgent",
        MockIncidentAgent
    )

    response = client.post(
        "/investigate",
        json={
            "scenario": "database",
            "include_llm": False
        }
    )

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "Incident investigation failed. "
        "Check the server logs for details."
    )

    assert "Sensitive internal database details" not in response.text


def test_upload_endpoint_handles_unexpected_error(monkeypatch):
    """Unexpected upload errors should return a safe HTTP 500."""

    def mock_collect_investigation_from_logs(
        raw_logs,
        incident_file,
        scenario,
        include_llm
    ):
        raise RuntimeError("Sensitive internal processing details")

    monkeypatch.setattr(
        "src.api.main.collect_investigation_from_logs",
        mock_collect_investigation_from_logs
    )

    response = client.post(
        "/investigate/upload",
        files={
            "file": (
                "production.log",
                b"2026-12-09 10:00:00 ERROR Database timeout",
                "text/plain"
            )
        }
    )

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "Uploaded log investigation failed. "
        "Check the server logs for details."
    )

    assert "Sensitive internal processing details" not in response.text
