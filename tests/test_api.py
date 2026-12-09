
from fastapi.testclient import TestClient

from src.api.main import app


client = TestClient(app)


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
