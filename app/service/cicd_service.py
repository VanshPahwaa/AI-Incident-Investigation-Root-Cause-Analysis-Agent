from app.rag.generate_embedding import generate_embeddings
from app.rag.vector_store import add_documents, get_all_documents
from app.schema.cicd_schema import IncidentItem

CICD_COLLECTION = "cicd_logs"


def ingest_logs(incidents: list[IncidentItem]) -> dict:
    if not incidents:
        return {"incidents_stored": 0, "collection": CICD_COLLECTION}

    texts = [
        (
            f"Stage: {inc.stage}\n"
            f"Error: {inc.error}\n"
            f"Cause: {inc.cause}\n"
            f"Resolution: {inc.resolution}"
        )
        for inc in incidents
    ]

    metadatas = [
        {
            "id": inc.id,
            "category": inc.category,
            "status": inc.status,
        }
        for inc in incidents
    ]

    embeddings = generate_embeddings(texts, task_type="RETRIEVAL_DOCUMENT")

    add_documents(
        collection_name=CICD_COLLECTION,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas,
    )
    return {"incidents_stored": len(incidents), "collection": CICD_COLLECTION}


def get_all_logs() -> list[dict]:
    data = get_all_documents(CICD_COLLECTION)
    return [
        {
            "id": doc_id,
            "document": doc,
            "metadata": meta,
            "embedding": emb,
        }
        for doc_id, doc, meta, emb in zip(
            data["ids"],
            data["documents"],
            data["metadatas"],
            data["embeddings"],
        )
    ]
