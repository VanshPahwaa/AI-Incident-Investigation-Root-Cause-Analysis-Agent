from app.rag.generate_embedding import generate_embeddings 
from app.rag.vector_store import retrieve_query_embedding
def retrieval_pipeline(question: str, k: int = 2, collection_name: str = "company_policy"):
    query_embedding = generate_embeddings(
        text=[question],
        task_type="RETRIEVAL_QUERY",
    )[0]
    results = retrieve_query_embedding(
        collection_name=collection_name,
        query_vector=query_embedding,
        top_k=k,
    )
    return results["documents"][0]

