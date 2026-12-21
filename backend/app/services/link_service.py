"""Business logic for links. Every function is scoped to one user.

This module knows nothing about HTTP, so later phases (RAG ingestion, MCP server)
can reuse it. The API maps its exceptions to 404 and 409 in app/main.py.
"""

from collections.abc import Mapping, Sequence
from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Link, User

EDITABLE_FIELDS = frozenset({"url", "title", "description"})


class LinkNotFoundError(Exception):
    """The link does not exist, or belongs to another user."""


class DuplicateLinkError(Exception):
    """The user has already saved this URL."""


def _commit(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        # The only unique constraint a link write can break is (user_id, url).
        raise DuplicateLinkError from exc


def list_links(db: Session, user: User) -> Sequence[Link]:
    """The user's links, newest first."""
    query = (
        select(Link)
        .where(Link.user_id == user.id)
        .order_by(Link.created_at.desc(), Link.id.desc())
    )
    return db.scalars(query).all()


def get_link(db: Session, user: User, link_id: int) -> Link:
    link = db.scalar(select(Link).where(Link.id == link_id, Link.user_id == user.id))
    if link is None:
        raise LinkNotFoundError
    return link


def create_link(
    db: Session, user: User, url: str, title: str | None = None, description: str | None = None
) -> Link:
    link = Link(user_id=user.id, url=url, title=title, description=description)
    db.add(link)
    _commit(db)
    db.refresh(link)
    return link


def update_link(db: Session, user: User, link_id: int, changes: Mapping[str, Any]) -> Link:
    """Set the given fields (any of url, title, description) and leave the rest as they are."""
    unknown = changes.keys() - EDITABLE_FIELDS
    if unknown:
        raise ValueError(f"Not editable: {', '.join(sorted(unknown))}")

    link = get_link(db, user, link_id)
    for field, value in changes.items():
        setattr(link, field, value)
    _commit(db)
    db.refresh(link)
    return link


def delete_link(db: Session, user: User, link_id: int) -> None:
    link = get_link(db, user, link_id)
    db.delete(link)
    db.commit()
