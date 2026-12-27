import os
from google import genai
from app.rag.gemini_client import client
from app.rag.generate_embedding import generate_embeddings
from app.rag.github_tools import get_recent_commits, read_repo_file
from app.rag.vector_store import retrieve_query_embedding

CICD_COLLECTION = "cicd_logs"

AGENT_SYSTEM_PROMPT = """
You are an autonomous CI/CD Incident Investigation and Root Cause Analysis Agent.
You have access to tools:
- search_past_incidents(query, top_k): search historical CI/CD incidents in the knowledge base.
- read_repo_file(owner, repo, path): inspect files in the GitHub repository (e.g. package.json, Dockerfile, workflow YAML).
- get_recent_commits(owner, repo, limit): check recent commits for breaking changes.

Investigate the error step by step:
1. Search past incidents for similar failures.
2. If owner and repo are provided, inspect relevant repo files or recent commits if needed.
3. Verify that the repository's tech stack/files actually match the error log. If they clearly do not match (e.g., a Python repo for a Node.js/MongoDB error), stop and clearly warn the user about the mismatch instead of guessing.
4. Otherwise, provide a clear Root Cause, Recommended Fix, and any referenced past incident IDs.
"""


def search_past_incidents(query: str, top_k: int = 3) -> list[dict]:
    """Search ChromaDB for historical CI/CD incidents matching the query."""
    query_vector = generate_embeddings([query], task_type="RETRIEVAL_QUERY")[0]
    results = retrieve_query_embedding(
        collection_name=CICD_COLLECTION,
        query_vector=query_vector,
        top_k=top_k,
    )
    docs = (results.get("documents") or [[]])[0]
    metas = (results.get("metadatas") or [[]])[0]
    return [{"document": d, "metadata": m} for d, m in zip(docs, metas)]


def run_autonomous_rca(
    error_log: str,
    owner: str | None = None,
    repo: str | None = None,
) -> dict:
    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    repo_info = f"GitHub Repo: {owner}/{repo}\n" if owner and repo else ""
    prompt = f"{repo_info}Investigate this CI/CD failure:\n\n{error_log}"

    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=genai.types.GenerateContentConfig(
            system_instruction=AGENT_SYSTEM_PROMPT,
            tools=[search_past_incidents, read_repo_file, get_recent_commits],
            temperature=0.2,
        ),
    )
    return {"analysis": response.text}
