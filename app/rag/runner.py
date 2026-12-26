from pathlib import Path

from app.rag.loader import chunk_text, load_documents
from app.rag.generate_embedding import generate_embeddings
from app.rag.vector_store import store_content
from app.rag.retrieval_pipeline import retrieval_pipeline
from app.rag.augmentation import build_prompt, generate_answer

BASE_DIR = Path(__file__).resolve().parent.parent


def ingest_company_policy():
    text = load_documents(BASE_DIR / "data" / "company_policy.txt")
    chunks = chunk_text(text, chunksize=40, overlap=10)
    embeddings = generate_embeddings(chunks)
    print(f"Generated {len(embeddings)} embeddings (dim={len(embeddings[0]) if embeddings else 0})")
    store_content(documents=chunks,embeddings=embeddings,collection_name="company_policy")
    return embeddings



def run():
    query="what is rule about work from home?"
    # ingest_company_policy()
    results = retrieval_pipeline(question=query)
    # for i, doc in enumerate(results, 1):
    #     print(f"Result {i}: {doc}\n")
    print("result",results[0])
    prompt = build_prompt(
    question=query,
    chunks=results[0])
    ans=generate_answer(prompt)
    print("ans",ans)
    


if __name__ == "__main__":
    run()
