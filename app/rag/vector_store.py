import uuid
import numpy as np
from sqlalchemy import delete, select, text

from app.database import Base, SessionLocal, engine
from app.model.vector_model import VectorDocument

_initialized = False


def _ensure_pgvector_ready() -> None:
    """Create the pgvector extension and vector_documents table once."""
    global _initialized
    if _initialized:
        return
    with engine.begin() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    Base.metadata.create_all(bind=engine, tables=[VectorDocument.__table__])
    _initialized = True


def store_content(collection_name: str, documents, embeddings):
    _ensure_pgvector_ready()
    with SessionLocal() as db:
        db.execute(
            delete(VectorDocument).where(
                VectorDocument.collection_name == collection_name
            )
        )
        for i, (doc, emb) in enumerate(zip(documents, embeddings)):
            db.add(
                VectorDocument(
                    id=f"{collection_name}_doc_{i}",
                    collection_name=collection_name,
                    document=doc,
                    doc_metadata=None,
                    embedding=list(emb),
                )
            )
        db.commit()


def add_documents(
    collection_name: str,
    documents: list[str],
    embeddings: list,
    metadatas: list[dict] | None = None,
):
    _ensure_pgvector_ready()
    metas = metadatas if metadatas is not None else [None] * len(documents)
    with SessionLocal() as db:
        for doc, emb, meta in zip(documents, embeddings, metas):
            db.add(
                VectorDocument(
                    id=str(uuid.uuid4()),
                    collection_name=collection_name,
                    document=doc,
                    doc_metadata=meta,
                    embedding=list(emb),
                )
            )
        db.commit()


def get_all_documents(collection_name: str) -> dict:
    _ensure_pgvector_ready()
    with SessionLocal() as db:
        rows = (
            db.execute(
                select(VectorDocument).where(
                    VectorDocument.collection_name == collection_name
                )
            )
            .scalars()
            .all()
        )
        return {
            "ids": [r.id for r in rows],
            "documents": [r.document for r in rows],
            "metadatas": [r.doc_metadata for r in rows],
            "embeddings": [list(r.embedding) for r in rows],
        }


def retrieve_query_embedding(collection_name: str, query_vector, top_k: int = 2):
    _ensure_pgvector_ready()
    query_list = list(query_vector)
    distance_col = VectorDocument.embedding.cosine_distance(query_list).label("distance")

    with SessionLocal() as db:
        rows = db.execute(
            select(VectorDocument, distance_col)
            .where(VectorDocument.collection_name == collection_name)
            .order_by(distance_col)
            .limit(top_k)
        ).all()

        return {
            "ids": [[row.VectorDocument.id for row in rows]],
            "documents": [[row.VectorDocument.document for row in rows]],
            "metadatas": [[row.VectorDocument.doc_metadata for row in rows]],
            "distances": [[float(row.distance) for row in rows]],
        }


def cosine_similarity(vector_a, vector_b) -> float:
    dot_product = np.dot(vector_a, vector_b)
    magnitude_a = np.linalg.norm(vector_a)
    magnitude_b = np.linalg.norm(vector_b)
    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0
    return float(dot_product / (magnitude_a * magnitude_b))
