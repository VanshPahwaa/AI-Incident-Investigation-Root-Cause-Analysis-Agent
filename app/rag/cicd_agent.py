import os
import requests
from app.exceptions import AppError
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
    """Search pgvector (PostgreSQL) for historical CI/CD incidents matching the query."""
    query_vector = generate_embeddings([query], task_type="RETRIEVAL_QUERY")[0]
    results = retrieve_query_embedding(
        collection_name=CICD_COLLECTION,
        query_vector=query_vector,
        top_k=top_k,
    )
    docs = (results.get("documents") or [[]])[0]
    metas = (results.get("metadatas") or [[]])[0]
    return [{"document": d, "metadata": m} for d, m in zip(docs, metas)]


TOOL_MAP = {
    "search_past_incidents": search_past_incidents,
    "read_repo_file": read_repo_file,
    "get_recent_commits": get_recent_commits,
}

TOOL_DECLARATIONS = [
    {
        "functionDeclarations": [
            {
                "name": "search_past_incidents",
                "description": "Search pgvector for historical CI/CD incidents matching the query.",
                "parameters": {
                    "type": "OBJECT",
                    "properties": {
                        "query": {"type": "STRING", "description": "Search query describing the error"},
                        "top_k": {"type": "INTEGER", "description": "Number of matches to return"},
                    },
                    "required": ["query"],
                },
            },
            {
                "name": "read_repo_file",
                "description": "Read a file from a GitHub repository by owner, repo, and file path.",
                "parameters": {
                    "type": "OBJECT",
                    "properties": {
                        "owner": {"type": "STRING", "description": "GitHub username or organization"},
                        "repo": {"type": "STRING", "description": "GitHub repository name"},
                        "path": {"type": "STRING", "description": "File path in the repository"},
                    },
                    "required": ["owner", "repo", "path"],
                },
            },
            {
                "name": "get_recent_commits",
                "description": "Fetch the most recent commits from a GitHub repository.",
                "parameters": {
                    "type": "OBJECT",
                    "properties": {
                        "owner": {"type": "STRING", "description": "GitHub username or organization"},
                        "repo": {"type": "STRING", "description": "GitHub repository name"},
                        "limit": {"type": "INTEGER", "description": "Number of recent commits to fetch"},
                    },
                    "required": ["owner", "repo"],
                },
            },
        ]
    }
]


def run_autonomous_rca(
    error_log: str,
    owner: str | None = None,
    repo: str | None = None,
    max_steps: int = 8,
) -> dict:
    api_key = os.getenv("GEMINI_KEY")
    if not api_key:
        raise AppError("GEMINI_KEY is not configured", status_code=500, expose=False)

    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"

    repo_info = f"GitHub Repo: {owner}/{repo}\n" if owner and repo else ""
    contents: list[dict] = [
        {"role": "user", "parts": [{"text": f"{repo_info}Investigate this CI/CD failure:\n\n{error_log}"}]}
    ]

    for _ in range(max_steps):
        res = requests.post(
            url,
            json={
                "systemInstruction": {"parts": [{"text": AGENT_SYSTEM_PROMPT}]},
                "contents": contents,
                "tools": TOOL_DECLARATIONS,
                "generationConfig": {"temperature": 0.2},
            },
            timeout=30,
        )
        if res.status_code != 200:
            raise AppError(f"Gemini API error: {res.status_code} {res.text}", status_code=502, expose=False)

        data = res.json()
        model_content = data["candidates"][0]["content"]
        parts = model_content.get("parts", [])
        function_calls = [p["functionCall"] for p in parts if "functionCall" in p]

        if not function_calls:
            text_parts = [p["text"] for p in parts if "text" in p]
            return {"analysis": "\n".join(text_parts)}

        contents.append(model_content)
        tool_responses = []
        for fc in function_calls:
            name = fc["name"]
            args = fc.get("args", {})
            fn = TOOL_MAP.get(name)
            result = fn(**args) if fn else {"error": f"Unknown tool: {name}"}
            tool_responses.append({
                "functionResponse": {
                    "name": name,
                    "response": {"result": result},
                }
            })
        contents.append({"role": "user", "parts": tool_responses})

    raise AppError("Agent exceeded maximum reasoning steps", status_code=500, expose=True)
