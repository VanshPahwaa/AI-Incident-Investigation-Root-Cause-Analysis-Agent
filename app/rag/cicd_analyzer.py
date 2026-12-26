import os
from google import genai
from app.rag.gemini_client import client

EXTRACTION_SYSTEM_PROMPT = """
You are a CI/CD log parser.
Extract only the relevant failure information from the raw CI/CD log:
- Stage (if identifiable)
- Core Error Message
- Failing Service/Tool/Dependency
Return a concise plain-text summary suitable for semantic search.
"""

ANALYSIS_SYSTEM_PROMPT = """
You are an expert CI/CD Incident Investigation and Root Cause Analysis assistant.
Using the retrieved historical incidents as reference, analyze the new CI/CD error.
Provide:
1. Likely Root Cause
2. Recommended Fix / Resolution Steps
3. Reference Incident IDs (if applicable from the context)
If the retrieved context does not match the error, state that clearly and give your best general diagnosis.
"""


def _get_model() -> str:
    return os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")


def extract_error_summary(error_log: str) -> str:
    response = client.models.generate_content(
        model=_get_model(),
        contents=f"Extract key failure details from this CI/CD log:\n\n{error_log}",
        config=genai.types.GenerateContentConfig(
            system_instruction=EXTRACTION_SYSTEM_PROMPT,
            temperature=0.1,
        ),
    )
    return response.text


def analyze_incident(
    error_log: str,
    extracted_info: str,
    context_docs: list[str],
) -> str:
    context = "\n\n---\n\n".join(context_docs) if context_docs else "No matching historical incidents found."
    prompt = f"""
Historical Reference Incidents:
{context}

Extracted Error Summary:
{extracted_info}

Raw Error Log:
{error_log}
"""
    response = client.models.generate_content(
        model=_get_model(),
        contents=prompt,
        config=genai.types.GenerateContentConfig(
            system_instruction=ANALYSIS_SYSTEM_PROMPT,
            temperature=0.2,
        ),
    )
    return response.text
