# AI Production Incident Investigator

An AI-assisted production incident investigation system that analyzes application logs, identifies recurring error patterns, predicts likely root-cause categories, retrieves relevant historical incidents, and generates AI-powered investigation recommendations.

Built with Python, FastAPI, Streamlit, Retrieval-Augmented Generation (RAG), ChromaDB, Sentence Transformers, Ollama, Qwen2.5, and Docker.

## Project Overview

Production application failures generate large volumes of logs. Identifying the source of an incident manually can be time-consuming.

The AI Production Incident Investigator helps developers investigate application failures by combining:

- Rule-based root-cause detection.
- Error pattern analysis.
- Semantic retrieval of historical logs.
- AI-generated technical hypotheses.
- An interactive incident investigation dashboard.

**Important:** The system predicts likely root-cause categories. Its predictions are not proof of the actual production root cause. AI-generated recommendations are explicitly treated as unverified suggestions.

## Key Features

### 1. Log Ingestion and Preprocessing
- Analyze simulated production incidents.
- Upload custom `.log` and `.txt` files.
- Validate and preprocess log entries.
- Handle invalid and malformed records.
- Support UTF-8 files up to 5 MB.

### 2. Error Pattern Detection
- Identify error and warning messages.
- Detect recurring error patterns.
- Analyze error frequencies.
- Summarize incident-related log information.

### 3. Rule-Based Root-Cause Detection
Supports four incident categories:

| Scenario | Diagnosis |
|---|---|
| Database | Database Connection Failure |
| Payment | Payment Gateway Failure |
| API | API Service Failure |
| Order | Order Processing Failure |

The Python rule engine produces a likely diagnosis and confidence assessment based on available evidence.

### 4. Retrieval-Augmented Generation (RAG)
- Generate semantic embeddings using Sentence Transformers.
- Store and retrieve historical production logs using ChromaDB.
- Retrieve similar incidents to support investigation.
- Persist historical records across container restarts.

Embedding model: `all-MiniLM-L6-v2`

### 5. AI-Powered Investigation Recommendations
- Integrated Ollama with Qwen2.5 1.5B.
- Generate technical hypotheses.
- Suggest investigation steps.
- Identify missing evidence.
- Keep AI-generated suggestions separate from verified application findings.

### 6. FastAPI Backend
REST API endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | API information |
| GET | `/health` | Health check |
| POST | `/investigate` | Investigate a simulated scenario |
| POST | `/investigate/upload` | Investigate an uploaded log file |

Interactive API documentation: `http://localhost:8000/docs`

### 7. Streamlit Dashboard
- Interactive incident investigation interface.
- Simulated scenario selection.
- Custom production log uploads.
- Investigation results and confidence assessment.
- Historical log retrieval.
- Optional Qwen AI recommendations.
- Investigation history.

## Application Screenshots

### 1. Application Dashboard

![Application Dashboard](docs/screenshots/dashboard.png)

### 2. Database Incident Investigation

![Database Investigation 1](docs/screenshots/database/database_Investigation_1.png)

![Database Investigation 2](docs/screenshots/database/database_Investigation_2.png)

![Database Investigation 3](docs/screenshots/database/database_Investigation_3.png)

![Database Investigation 4](docs/screenshots/database/database_Investigation_4.png)

![Database Investigation 5](docs/screenshots/database/database_Investigation_5.png)

![Database Investigation 6](docs/screenshots/database/database_Investiagation_6.png)

### 3. Payment Incident Investigation

![Payment Investigation 1](docs/screenshots/payment/payment-investigation_1.png)

![Payment Investigation 2](docs/screenshots/payment/payment_Investigation_2.png)

![Payment Investigation 3](docs/screenshots/payment/payment_Investigation_3.png)

![Payment Investigation 4](docs/screenshots/payment/payment_Investigation_4.png)

![Payment Investigation 5](docs/screenshots/payment/payment_Investigation_5.png)

![Payment Investigation 6](docs/screenshots/payment/payment_Investigstion_6.png)

### 4. Uploaded Production Log Investigation

![Uploaded Log Investigation 1](docs/screenshots/upload/Upload_logfile_1.png)

![Uploaded Log Investigation 2](docs/screenshots/upload/Upload_logfile_2.png)

![Uploaded Log Investigation 3](docs/screenshots/upload/Upload_logfile_3.png)

![Uploaded Log Investigation 4](docs/screenshots/upload/Upload_logfile_4.png)

![Uploaded Log Investigation 5](docs/screenshots/upload/Upload_logfile_5.png)

![Uploaded Log Investigation 6](docs/screenshots/upload/Upload_logfile_6.png)

![Uploaded Log Investigation 7](docs/screenshots/upload/Upload_logfile_7.png)

### 5. API Documentation

![FastAPI Swagger Documentation](docs/screenshots/api-documentation.png)

## System Architecture

```mermaid
flowchart TD
    A[User / Developer] --> B[Streamlit Dashboard]
    B --> C[FastAPI Backend]
    C --> D[Log Ingestion]
    D --> E[Preprocessing]
    E --> F[Error Pattern Detection]
    F --> G[Rule-Based Root Cause Detection]
    G --> H[Incident Investigation Agent]
    H --> I[Sentence Transformers]
    I --> J[ChromaDB Historical Log Retrieval]
    H --> K[Ollama + Qwen2.5]
    J --> L[Investigation Report]
    K --> L
    L --> B
```

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python 3.12 |
| Data Processing | Pandas |
| Backend | FastAPI, Uvicorn |
| Frontend | Streamlit |
| Embeddings | Sentence Transformers |
| Vector Database | ChromaDB |
| RAG | Retrieval-Augmented Generation |
| LLM Runtime | Ollama |
| AI Model | Qwen2.5 1.5B |
| Testing | Pytest |
| Containerization | Docker, Docker Compose |
| Version Control | Git, GitHub |

## Project Structure

```text
AI-Production-Incident-Investigator/
│
├── data/
│   ├── logs/
│   └── simulations/
│
├── src/
│   ├── agents/
│   ├── analysis/
│   ├── api/
│   ├── ingestion/
│   ├── llm/
│   ├── preprocessing/
│   └── retrieval/
│
├── frontend/
│   └── app.py
│
├── Scripts/
│   └── migrate_chroma_to_docker.py
│
├── tests/
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .dockerignore
└── README.md
```

## Local Deployment Using Docker

### Prerequisites

- Windows, Linux, or macOS.
- Docker Desktop or Docker Engine.
- Docker Compose.
- Sufficient memory and disk space for the application and local AI model.

### Step 1: Clone the Repository

```bash
git clone https://github.com/MEENAKSHI300804/AI-Production-Incident-Investigator.git
cd AI-Production-Incident-Investigator
```

### Step 2: Build Docker Images

```bash
docker compose build
```

### Step 3: Start the Application

```bash
docker compose up -d
```

### Step 4: Check Running Containers

```bash
docker compose ps
```

The application uses the following services:

- FastAPI backend.
- Streamlit frontend.
- Ollama AI model service.
- Ollama model initialization service.

### Step 5: Access the Application

| Service | Local URL |
|---|---|
| Streamlit Dashboard | http://localhost:8501 |
| FastAPI Backend | http://localhost:8000 |
| Swagger API Documentation | http://localhost:8000/docs |
| Ollama API | http://localhost:11434 |

### Step 6: Verify API Health

```bash
curl http://localhost:8000/health
```

Expected response:

```json
{
  "status