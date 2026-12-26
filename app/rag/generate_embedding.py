from google import genai
from app.rag.gemini_client import client

GEMINI_MODEL = "gemini-embedding-2"
DIMENSIONS = 768


def generate_embeddings(text: list[str], task_type: str = "RETRIEVAL_DOCUMENT"):
    embeddings = []
    for chunk in text:
        result = client.models.embed_content(
            model=GEMINI_MODEL,
            contents=chunk,
            config=genai.types.EmbedContentConfig(
                task_type=task_type,
                output_dimensionality=DIMENSIONS,
            ),
        )
        embeddings.append(result.embeddings[0].values)
    return embeddings
