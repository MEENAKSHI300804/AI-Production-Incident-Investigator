
from pathlib import Path

from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel, Field

from src.agents.incident_agent import IncidentAgent
from src.analysis.run_simulated_investigation import (
    collect_investigation_from_logs
)


app = FastAPI(
    title="AI Production Incident Investigator",
    description=(
        "An AI-assisted system for investigating "
        "production incidents using log analysis, "
        "historical retrieval, and AI recommendations. "
        "Supports both simulated investigations and "
        "uploaded log files."
    ),
    version="1.0.0"
)

MAX_FILE_SIZE = 5 * 1024 * 1024

ALLOWED_EXTENSIONS = {".log", ".txt"}


class InvestigationRequest(BaseModel):
    """
    Request model for starting a simulated investigation.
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
    Run an investigation using a predefined failure scenario.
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


@app.post("/investigate/upload")
async def investigate_uploaded_logs(
    file: UploadFile = File(
        ...,
        description="Upload a .log or .txt production log file"
    ),
    include_llm: bool = False
):
    """
    Investigate a user-uploaded log file.
    """

    # Step 1: Validate the filename and extension.
    filename = file.filename or ""

    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only .log and .txt files are supported."
        )

    try:
        # Step 2: Read the uploaded file.
        file_content = await file.read()

        # Step 3: Validate file size.
        if not file_content:
            raise HTTPException(
                status_code=400,
                detail="The uploaded file is empty."
            )

        if len(file_content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="File size exceeds the 5 MB limit."
            )

        # Step 4: Decode the file.
        try:
            decoded_content = file_content.decode("utf-8-sig")

        except UnicodeDecodeError as error:
            raise HTTPException(
                status_code=400,
                detail="File must contain valid UTF-8 text."
            ) from error

        # Step 5: Convert file contents into individual log entries.
        raw_logs = decoded_content.splitlines()

        if not raw_logs or not any(line.strip() for line in raw_logs):
            raise HTTPException(
                status_code=400,
                detail="The uploaded file contains no log entries."
            )

        # Step 6: Run the shared investigation pipeline.
        report = collect_investigation_from_logs(
            raw_logs=raw_logs,
            incident_file=Path(filename).name,
            scenario="uploaded",
            include_llm=include_llm
        )

        # Step 7: Return the investigation report.
        return {
            "status": "success",
            "filename": Path(filename).name,
            "investigation_type": "uploaded_logs",
            "investigation_report": report
        }

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=(
                "Uploaded log investigation failed. "
                "Check the server logs for details."
            )
        ) from error

    finally:
        await file.close()
