
from src.analysis.run_simulated_investigation import (
    collect_investigation_data
)

from src.simulator.failure_simulator import FAILURE_SCENARIOS


class IncidentAgent:
    """
    Coordinates the production incident investigation workflow.

    Existing Python modules perform diagnosis and retrieval.
    The LLM provides advisory recommendations only.
    """

    def __init__(self, include_llm=True):

        if not isinstance(include_llm, bool):
            raise ValueError(
                "include_llm must be True or False."
            )

        self.include_llm = include_llm

    def validate_scenario(self, scenario):
        """
        Validate and normalize the incident scenario.
        """

        if not isinstance(scenario, str):
            raise ValueError(
                "Scenario must be a string."
            )

        scenario = scenario.strip().lower()

        if not scenario:
            raise ValueError(
                "Scenario cannot be empty."
            )

        if scenario not in FAILURE_SCENARIOS:
            available = ", ".join(FAILURE_SCENARIOS.keys())

            raise ValueError(
                f"Invalid scenario '{scenario}'. "
                f"Available scenarios: {available}"
            )

        return scenario

    def validate_report(self, report):
        """
        Check whether the investigation pipeline returned
        the expected report sections.
        """

        if not isinstance(report, dict):
            raise RuntimeError(
                "Investigation pipeline returned an invalid report."
            )

        required_sections = [
            "verified_investigation",
            "historical_retrieval",
            "llm_analysis",
            "llm_analysis_status"
        ]

        for section in required_sections:

            if section not in report:
                raise RuntimeError(
                    f"Investigation report is missing: {section}"
                )

        if not isinstance(
            report["verified_investigation"],
            dict
        ):
            raise RuntimeError(
                "Verified investigation must be a dictionary."
            )

        if not isinstance(
            report["historical_retrieval"],
            dict
        ):
            raise RuntimeError(
                "Historical retrieval must be a dictionary."
            )

        if not isinstance(
            report["llm_analysis_status"],
            str
        ):
            raise RuntimeError(
                "LLM analysis status must be a string."
            )

        return report

    def run(self, scenario):
        """
        Execute the incident investigation workflow.
        """

        # Step 1: Validate the requested scenario
        selected_scenario = self.validate_scenario(
            scenario
        )

        print("\nINCIDENT AGENT STARTED")
        print("======================")

        print(
            "Selected scenario:",
            selected_scenario
        )

        # Step 2: Delegate investigation to existing modules
        print("\nStarting investigation workflow...")

        report = collect_investigation_data(
            scenario=selected_scenario,
            include_llm=self.include_llm
        )

        # Step 3: Validate the investigation output
        report = self.validate_report(report)

        print("\nInvestigation workflow completed.")

        print(
            "Verified diagnosis:",
            report["verified_investigation"][
                "predicted_root_cause"
            ]
        )

        print(
            "LLM status:",
            report["llm_analysis_status"]
        )

        return report


def run_incident_agent(scenario, include_llm=True):
    """
    Public function for running the incident agent.
    """

    agent = IncidentAgent(
        include_llm=include_llm
    )

    return agent.run(scenario)
