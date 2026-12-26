import uuid
import chromadb
import numpy as np

client =chromadb.PersistentClient(path="./chroma_db")

def store_content(collection_name:str, documents,embeddings):
    try:
        client.delete_collection(name=collection_name)
    except Exception:
        pass
    collection=client.create_collection(name=collection_name)
    ids = [f"doc_{i}" for i in range(len(documents))]
    collection.add(ids=ids, documents=documents, embeddings=embeddings)
    

def add_documents(
    collection_name: str,
    documents: list[str],
    embeddings: list,
    metadatas: list[dict] | None = None,
):
    collection = client.get_or_create_collection(name=collection_name)
    ids = [str(uuid.uuid4()) for _ in documents]
    collection.add(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas,
    )


def get_all_documents(collection_name: str) -> dict:
    collection = client.get_or_create_collection(name=collection_name)
    data = collection.get(include=["documents", "metadatas", "embeddings"])
    embeddings = data.get("embeddings")
    if embeddings is None:
        embeddings = []
    data["embeddings"] = [
        emb.tolist() if hasattr(emb, "tolist") else emb for emb in embeddings
    ]
    return data


def retrieve_query_embedding(collection_name:str, query_vector,top_k:int=2):
    try:
        collection=client.get_collection(name=collection_name)
    except:
        raise ValueError("Collection not found")
    results=collection.query(query_embeddings=[query_vector],n_results=top_k)
    return results


def cosine_similarity(
    vector_a,
    vector_b
) -> float:

    dot_product = np.dot(
        vector_a,
        vector_b
    )

    magnitude_a = np.linalg.norm(vector_a)

    magnitude_b = np.linalg.norm(vector_b)

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    similarity = dot_product / (
        magnitude_a * magnitude_b
    )

    return float(similarity)