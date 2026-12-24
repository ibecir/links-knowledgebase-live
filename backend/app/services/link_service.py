"""Business logic for links. Every function acts on behalf of one user.

A user can reach their own links and the links shared with them, directly or through
a team. See the access rules in specs/tech-stack.md.

This module knows nothing about HTTP, so later phases (RAG ingestion, MCP server)
can reuse it. The API maps its exceptions to status codes in app/main.py.
"""

from collections.abc import Mapping, Sequence
from typing import Any

from sqlalchemy import ColumnElement, delete, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import (
    Link,
    LinkChunk,
    LinkHealth,
    LinkShare,
    LinkStatus,
    SharePermission,
    TeamMember,
    User,
)

EDITABLE_FIELDS = frozenset({"url", "title", "description"})


class LinkNotFoundError(Exception):
    """The link does not exist, or the user has no access to it."""


class DuplicateLinkError(Exception):
    """The user has already saved this URL."""


class OwnerDuplicateLinkError(Exception):
    """An editor changed the URL to one the link's owner has already saved."""


class LinkForbiddenError(Exception):
    """The user can see the link, but is not allowed to do this with it."""


def _commit(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        # The only unique constraint a link write can break is (user_id, url).
        raise DuplicateLinkError from exc


def list_links(db: Session, user: User) -> Sequence[Link]:
    """The user's own links, newest first."""
    query = (
        select(Link)
        .where(Link.user_id == user.id)
        .order_by(Link.created_at.desc(), Link.id.desc())
    )
    return db.scalars(query).all()


def shares_reaching(user: User) -> ColumnElement[bool]:
    """Condition on LinkShare: shared with the user directly, or with one of their teams."""
    my_teams = select(TeamMember.team_id).where(TeamMember.user_id == user.id)
    return or_(LinkShare.user_id == user.id, LinkShare.team_id.in_(my_teams))


def _get_link_and_permission(
    db: Session, user: User, link_id: int
) -> tuple[Link, SharePermission]:
    """The link and the user's strongest permission on it. The owner can always edit."""
    link = db.get(Link, link_id)
    if link is None:
        raise LinkNotFoundError
    if link.user_id == user.id:
        return link, SharePermission.EDIT

    permissions = db.scalars(
        select(LinkShare.permission).where(LinkShare.link_id == link.id, shares_reaching(user))
    ).all()
    if not permissions:
        raise LinkNotFoundError
    if SharePermission.EDIT in permissions:
        return link, SharePermission.EDIT
    return link, SharePermission.VIEW


def get_link(db: Session, user: User, link_id: int) -> Link:
    """A link the user owns or that is shared with them."""
    return _get_link_and_permission(db, user, link_id)[0]


def get_owned_link(db: Session, user: User, link_id: int) -> Link:
    """A link for an action only its owner may take, such as deleting or sharing it."""
    link = get_link(db, user, link_id)
    if link.user_id != user.id:
        raise LinkForbiddenError
    return link


def create_link(
    db: Session, user: User, url: str, title: str | None = None, description: str | None = None
) -> Link:
    link = Link(user_id=user.id, url=url, title=title, description=description)
    db.add(link)
    _commit(db)
    return link


def update_link(db: Session, user: User, link_id: int, changes: Mapping[str, Any]) -> Link:
    """Set the given fields (any of url, title, description) and leave the rest as they are."""
    unknown = changes.keys() - EDITABLE_FIELDS
    if unknown:
        raise ValueError(f"Not editable: {', '.join(sorted(unknown))}")

    link, permission = _get_link_and_permission(db, user, link_id)
    if permission != SharePermission.EDIT:
        raise LinkForbiddenError
    is_owner = link.user_id == user.id
    if changes.get("url", link.url) != link.url:
        # The last check and the ingested content were about the old URL.
        link.status = LinkStatus.PENDING
        db.execute(delete(LinkChunk).where(LinkChunk.link_id == link.id))
        link.health = LinkHealth.UNCHECKED
        link.health_detail = None
        link.health_checked_at = None
    for field, value in changes.items():
        setattr(link, field, value)
    try:
        _commit(db)
    except DuplicateLinkError as exc:
        if is_owner:
            raise
        raise OwnerDuplicateLinkError from exc
    db.refresh(link)  # updated_at is set by the database, and only inserts return such values
    return link


def delete_link(db: Session, user: User, link_id: int) -> None:
    link = get_owned_link(db, user, link_id)
    db.delete(link)
    db.commit()
