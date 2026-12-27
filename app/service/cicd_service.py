from app.rag.cicd_agent import run_autonomous_rca
from app.rag.cicd_analyzer import analyze_incident, extract_error_summary
from app.rag.generate_embedding import generate_embeddings
from app.rag.vector_store import add_documents, get_all_documents, retrieve_query_embedding
from app.schema.cicd_schema import AgentAnalyzeRequest, AnalyzeErrorRequest, IncidentItem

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


def analyze_error(req: AnalyzeErrorRequest) -> dict:
    # 1. Extract relevant info from raw error log using AI
    extracted_info = extract_error_summary(req.error_log)

    # 2. Embed extracted info and run semantic search in ChromaDB
    query_vector = generate_embeddings([extracted_info], task_type="RETRIEVAL_QUERY")[0]
    search_results = retrieve_query_embedding(
        collection_name=CICD_COLLECTION,
        query_vector=query_vector,
        top_k=req.top_k,
    )

    matched_docs = (search_results.get("documents") or [[]])[0]
    matched_metas = (search_results.get("metadatas") or [[]])[0]

    # 3. Generate root cause & fix using AI with retrieved context
    analysis = analyze_incident(
        error_log=req.error_log,
        extracted_info=extracted_info,
        context_docs=matched_docs,
    )

    return {
        "extracted_info": extracted_info,
        "matched_incidents": [
            {"document": doc, "metadata": meta}
            for doc, meta in zip(matched_docs, matched_metas)
        ],
        "analysis": analysis,
    }


def analyze_with_agent(req: AgentAnalyzeRequest) -> dict:
    return run_autonomous_rca(
        error_log=req.error_log,
        owner=req.owner,
        repo=req.repo,
    )
