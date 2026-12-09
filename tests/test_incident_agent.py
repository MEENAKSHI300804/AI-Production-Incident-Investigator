
import pytest

from src.agents.incident_agent import IncidentAgent


@pytest.fixture
def valid_report():
    """
    Sample report returned by the investigation pipeline.
    """

    return {
        "verified_investigation": {
            "predicted_root_cause": "Database Connection Failure"
        },
        "historical_retrieval": {
            "retrieved_count": 3
        },
        "llm_analysis": "Check database connection pool settings.",
        "llm_analysis_status": (
            "Completed - AI suggestions are unverified"
        )
    }


def test_agent_initialization():

    agent = IncidentAgent(include_llm=False)

    assert agent.include_llm is False


def test_agent_rejects_invalid_llm_setting():

    with pytest.raises(ValueError):
        IncidentAgent(include_llm="yes")


def test_validate_scenario_normalizes_input():

    agent = IncidentAgent(include_llm=False)

    result = agent.validate_scenario(" DATABASE ")

    assert result == "database"


def test_validate_scenario_rejects_invalid_input():

    agent = IncidentAgent(include_llm=False)

    with pytest.raises(ValueError):
        agent.validate_scenario("invalid_scenario")


def test_validate_report_rejects_non_dictionary():

    agent = IncidentAgent(include_llm=False)

    with pytest.raises(RuntimeError):
        agent.validate_report("invalid report")


def test_validate_report_rejects_missing_sections():

    agent = IncidentAgent(include_llm=False)

    incomplete_report = {
        "verified_investigation": {}
    }

    with pytest.raises(RuntimeError):
        agent.validate_report(incomplete_report)


def test_validate_report_accepts_valid_report(valid_report):

    agent = IncidentAgent(include_llm=False)

    result = agent.validate_report(valid_report)

    assert result == valid_report


def test_agent_runs_investigation_successfully(
    monkeypatch,
    valid_report
):

    agent = IncidentAgent(include_llm=False)

    captured_arguments = {}

    def mock_collect_investigation_data(
        scenario,
        include_llm=False
    ):

        captured_arguments["scenario"] = scenario
        captured_arguments["include_llm"] = include_llm

        return valid_report

    monkeypatch.setattr(
        "src.agents.incident_agent.collect_investigation_data",
        mock_collect_investigation_data
    )

    result = agent.run(" DATABASE ")

    assert result == valid_report

    assert captured_arguments["scenario"] == "database"

    assert captured_arguments["include_llm"] is False

    assert (
        result["verified_investigation"]["predicted_root_cause"]
        == "Database Connection Failure"
    )


def test_agent_rejects_invalid_report_from_pipeline(
    monkeypatch
):

    agent = IncidentAgent(include_llm=False)

    monkeypatch.setattr(
        "src.agents.incident_agent.collect_investigation_data",
        lambda scenario, include_llm=False: None
    )

    with pytest.raises(RuntimeError):
        agent.run("database")
