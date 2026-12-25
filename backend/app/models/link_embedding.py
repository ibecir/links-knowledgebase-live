from pgvector.sqlalchemy import VECTOR
from sqlalchemy import Computed, ForeignKey, Text
from sqlalchemy.dialects.postgresql import TSVECTOR
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class LinkEmbedding(Base):
    """One chunk of a link's page, searchable by meaning (embedding) and by words (tokens)."""

    __tablename__ = "link_embeddings"

    id: Mapped[int] = mapped_column(primary_key=True)
    link_id: Mapped[int] = mapped_column(ForeignKey("links.id", ondelete="CASCADE"), index=True)
    content: Mapped[str] = mapped_column(Text)
    embedding: Mapped[list[float]] = mapped_column(VECTOR(768))  # what nomic-embed-text returns
    fulltext_tokens: Mapped[str] = mapped_column(
        TSVECTOR, Computed("to_tsvector('english', content)", persisted=True)
    )
