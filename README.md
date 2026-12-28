# AI Incident Investigation & Root Cause Analysis Agent

An AI-powered CI/CD incident investigation and root cause analysis (RCA) system built with **FastAPI**, **Google Gemini**, **PostgreSQL (`pgvector`)**, and **Next.js**.

It supports both a **structured RAG pipeline** and an **autonomous tool-calling agent** that searches historical incidents in `pgvector` and inspects live GitHub repositories (files and recent commits) to diagnose CI/CD failures.

---

## Features

- **Autonomous RCA Agent (`POST /cicd/agent/analyze`):** Uses Gemini function calling to autonomously decide when to:
  - `search_past_incidents(query, top_k)` — semantic search over historical CI/CD incidents in PostgreSQL (`pgvector`)
  - `read_repo_file(owner, repo, path)` — inspect files (`package.json`, `Dockerfile`, workflow YAML, etc.) via the GitHub REST API
  - `get_recent_commits(owner, repo, limit)` — check recent commits for breaking changes
  - Includes a **repo/log mismatch guard** to warn if the provided GitHub repo does not match the error log.
- **Structured RAG Pipeline (`POST /cicd/analyze` & `POST /cicd/analyze/raw`):** Extracts key error signals, embeds them with `RETRIEVAL_QUERY`, retrieves top-k matching incidents, and generates a root cause & fix.
- **Incident Knowledge Base (`POST /cicd/logs`, `GET /cicd/logs`):** Ingests structured CI/CD incident records with metadata (`id`, `category`, `status`) using `RETRIEVAL_DOCUMENT` embeddings.
- **Centralized Error Handling:** Custom `AppError` exception class with global FastAPI exception handlers.
- **Next.js Frontend:** Clean UI with Markdown rendering (`react-markdown`) for analyzing errors, ingesting incidents, and browsing the knowledge base.

---

## Tech Stack

- **Backend:** Python 3.13, FastAPI, SQLAlchemy, Alembic, Pydantic, pgvector, Google Gemini API
- **Frontend:** Next.js (App Router), TypeScript, Tailwind CSS, `react-markdown`
- **Database / Vector Store:** PostgreSQL + `pgvector` (cosine similarity search)

---

## Project Structure

```text
fastapi/
├── alembic/                  # Database migrations
├── app/
│   ├── main.py               # FastAPI app, CORS, global exception handlers
│   ├── exceptions.py         # Custom AppError class
│   ├── database.py           # SQLAlchemy engine & session
│   ├── controller/           # Request/response controllers
│   ├── service/              # Business logic
│   ├── routes/               # API route definitions
│   ├── schema/               # Pydantic schemas
│   ├── model/                # SQLAlchemy + pgvector models
│   └── rag/
│       ├── gemini_client.py      # Shared Gemini client
│       ├── generate_embedding.py # Gemini embeddings (document & query)
│       ├── vector_store.py       # pgvector storage & cosine similarity retrieval
│       ├── cicd_analyzer.py      # Structured RAG extraction & analysis
│       ├── cicd_agent.py         # Autonomous tool-calling RCA agent
│       └── github_tools.py       # GitHub REST API tools
└── .gitignore
```

---

## Setup & Running Locally

### 1. Backend (`fastapi/`)

```powershell
cd fastapi
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt  # or install fastapi, uvicorn, sqlalchemy, alembic, pgvector, psycopg, google-genai, python-dotenv, requests
```

Create a `.env` file in `fastapi/`:

```env
DATABASE_URL="postgresql://postgres:YOUR_PASSWORD@localhost:5432/fastapidb"
GEMINI_KEY="your_gemini_api_key"
GEMINI_MODEL="gemini-3.5-flash-lite"
# Optional: for private GitHub repos or higher rate limits
# GITHUB_TOKEN="your_github_pat"
```

Start the FastAPI server:

```powershell
uvicorn app.main:app --reload
```

API docs will be available at `http://localhost:8000/docs`.

### 2. Frontend (`frontend/`)

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000`.

---

## API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/cicd/logs` | Ingest a JSON array of historical CI/CD incidents into `pgvector` |
| `GET` | `/cicd/logs` | Retrieve all stored incidents, metadata, and embeddings |
| `POST` | `/cicd/analyze` | Analyze an error log using the structured RAG pipeline (JSON) |
| `POST` | `/cicd/analyze/raw` | Analyze a raw multi-line error log (`text/plain`) |
| `POST` | `/cicd/agent/analyze` | Run the autonomous RCA agent with GitHub + `pgvector` tools |
