import base64
import os
import requests


def _github_headers() -> dict[str, str]:
    headers = {"Accept": "application/vnd.github+json"}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def read_repo_file(owner: str, repo: str, path: str) -> str:
    """Read a file from a GitHub repository by owner, repo, and file path."""
    url = f"https://api.github.com/repos/{owner}/{repo}/contents/{path}"
    res = requests.get(url, headers=_github_headers(), timeout=10)
    if res.status_code != 200:
        return f"Error reading {path}: {res.status_code} {res.text}"

    data = res.json()
    content = data.get("content", "")
    if data.get("encoding") == "base64" and content:
        return base64.b64decode(content).decode("utf-8", errors="replace")
    return str(data)


def get_recent_commits(owner: str, repo: str, limit: int = 5) -> list[dict]:
    """Fetch the most recent commits from a GitHub repository."""
    url = f"https://api.github.com/repos/{owner}/{repo}/commits"
    res = requests.get(
        url,
        headers=_github_headers(),
        params={"per_page": limit},
        timeout=10,
    )
    if res.status_code != 200:
        return [{"error": f"Failed to fetch commits: {res.status_code}"}]

    return [
        {
            "sha": c.get("sha", "")[:7],
            "message": c.get("commit", {}).get("message", ""),
            "author": c.get("commit", {}).get("author", {}).get("name", ""),
            "date": c.get("commit", {}).get("author", {}).get("date", ""),
        }
        for c in res.json()
    ]
