from pgvector.sqlalchemy import Vector
from sqlalchemy import JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class VectorDocument(Base):
    __tablename__ = "vector_documents"

    id: Mapped[str] = mapped_column(String(100), primary_key=True)
    collection_name: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    document: Mapped[str] = mapped_column(Text, nullable=False)
    doc_metadata: Mapped[dict | None] = mapped_column("metadata", JSON, nullable=True)
    embedding: Mapped[list[float]] = mapped_column(Vector(768), nullable=False)
