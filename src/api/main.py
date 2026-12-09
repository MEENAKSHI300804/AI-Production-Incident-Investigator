
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from src.agents.incident_agent import IncidentAgent


app = FastAPI(
    title="AI Production Incident Investigator",
    description=(
        "An AI-assisted system for investigating "
        "production incidents using log analysis, "
        "historical retrieval, and AI recommendations."
    ),
    version="1.0.0"
)


class InvestigationRequest(BaseModel):
    """
    Request model for starting an incident investigation.
    """

    scenario: str = Field(
        ...,
        min_length=1,
        description="Incident scenario: database, payment, api, or order"
    )

    include_llm: bool = Field(
        default=True,
        description="Whether to generate AI recommendations using Qwen"
    )


@app.get("/")
def root():
    """
    Root endpoint to confirm that the API is running.
    """

    return {
        "message": (
            "AI Production Incident Investigator API is running."
        ),
        "status": "healthy"
    }


@app.get("/health")
def health_check():
    """
    Health-check endpoint.
    """

    return {
        "status": "healthy",
        "service": "incident-investigator-api"
    }


@app.post("/investigate")
def investigate_incident(request: InvestigationRequest):
    """
    Run the incident investigation workflow.
    """

    try:

        agent = IncidentAgent(
            include_llm=request.include_llm
        )

        report = agent.run(
            request.scenario
        )

        return {
            "status": "success",
            "scenario": request.scenario.strip().lower(),
            "investigation_report": report
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=(
                "Incident investigation failed. "
                "Check the server logs for details."
            )
        ) from error
