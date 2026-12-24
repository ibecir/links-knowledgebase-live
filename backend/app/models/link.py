from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import TYPE_CHECKING

from pgvector.sqlalchemy import VECTOR
from sqlalchemy import Computed, DateTime, Enum, ForeignKey, String, Text, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import TSVECTOR
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.user import User


class LinkStatus(StrEnum):
    """Lifecycle of a link's RAG ingestion. Every link starts as `pending`."""

    PENDING = "pending"
    PROCESSING = "processing"
    INGESTED = "ingested"
    FAILED = "failed"


class LinkHealth(StrEnum):
    """Whether the URL still works. Written by the n8n workflows, not by the API."""

    UNCHECKED = "unchecked"
    OK = "ok"
    BROKEN = "broken"
    UNSURE = "unsure"


class Link(Base):
    __tablename__ = "links"
    __table_args__ = (UniqueConstraint("user_id", "url", name="uq_links_user_id_url"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    url: Mapped[str] = mapped_column(String(2083))
    title: Mapped[str | None] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text)
    status: Mapped[LinkStatus] = mapped_column(
        Enum(
            LinkStatus,
            name="link_status",
            values_callable=lambda statuses: [s.value for s in statuses],
        ),
        default=LinkStatus.PENDING,
        server_default=LinkStatus.PENDING.value,
    )
    health: Mapped[LinkHealth] = mapped_column(
        Enum(
            LinkHealth,
            name="link_health",
            values_callable=lambda values: [v.value for v in values],
        ),
        default=LinkHealth.UNCHECKED,
        server_default=LinkHealth.UNCHECKED.value,
    )
    health_detail: Mapped[str | None] = mapped_column(String(255))
    health_checked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    # statement_timestamp(), not now(): now() is fixed for the whole transaction,
    # so an update in the same transaction as the insert would not move it.
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.statement_timestamp()
    )

    user: Mapped[User] = relationship(back_populates="links")


class LinkChunk(Base):
    """A piece of an ingested page. Its user is the link's owner."""

    __tablename__ = "link_chunks"

    id: Mapped[int] = mapped_column(primary_key=True)
    link_id: Mapped[int] = mapped_column(ForeignKey("links.id", ondelete="CASCADE"), index=True)
    content: Mapped[str] = mapped_column(Text)
    embedding: Mapped[list[float]] = mapped_column(VECTOR(768))  # the size of nomic-embed-text
    fulltext_tokens: Mapped[str] = mapped_column(
        TSVECTOR, Computed("to_tsvector('english', content)", persisted=True)
    )
