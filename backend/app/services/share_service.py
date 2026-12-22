"""Business logic for sharing links with users and teams.

Only a link's owner manages its shares; `link_service` decides what recipients may do.
"""

from collections.abc import Sequence
from dataclasses import dataclass, field

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.models import Link, LinkShare, SharePermission, Team, User
from app.services import auth_service, team_service
from app.services.link_service import get_owned_link, shares_reaching


class ShareNotFoundError(Exception):
    """The link has no such share."""


class AlreadySharedError(Exception):
    """The link is already shared with this user or team."""


class ShareWithSelfError(Exception):
    """The owner tried to share a link with themselves."""


@dataclass
class SharedLink:
    """A link shared with a user, and how it reached them."""

    link: Link
    owner_email: str
    permission: SharePermission = SharePermission.VIEW
    shared_directly: bool = False
    teams: list[str] = field(default_factory=list)


def list_shared_links(db: Session, user: User) -> list[SharedLink]:
    """Links shared with the user, newest first. Each link appears once."""
    rows = db.execute(
        select(Link, User.email, LinkShare.permission, Team.name)
        .join(User, User.id == Link.user_id)
        .join(LinkShare, LinkShare.link_id == Link.id)
        .outerjoin(Team, Team.id == LinkShare.team_id)
        .where(shares_reaching(user), Link.user_id != user.id)
        .order_by(Link.created_at.desc(), Link.id.desc(), Team.name)
    )
    shared: dict[int, SharedLink] = {}
    for link, owner_email, permission, team_name in rows:
        item = shared.setdefault(link.id, SharedLink(link, owner_email))
        if permission == SharePermission.EDIT:
            item.permission = permission
        if team_name is None:
            item.shared_directly = True
        else:
            item.teams.append(team_name)
    return list(shared.values())


def list_shares(db: Session, user: User, link_id: int) -> Sequence[LinkShare]:
    link = get_owned_link(db, user, link_id)
    query = (
        select(LinkShare)
        .where(LinkShare.link_id == link.id)
        .order_by(LinkShare.id)
        .options(selectinload(LinkShare.user), selectinload(LinkShare.team))
    )
    return db.scalars(query).all()


def _create_share(db: Session, share: LinkShare) -> LinkShare:
    db.add(share)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise AlreadySharedError from exc
    db.refresh(share)
    return share


def share_with_user(
    db: Session, user: User, link_id: int, email: str, permission: SharePermission
) -> LinkShare:
    """Share with a person, creating the user if this email has never signed in."""
    link = get_owned_link(db, user, link_id)
    recipient = auth_service.get_or_create_user(db, email)
    if recipient.id == user.id:
        raise ShareWithSelfError
    return _create_share(
        db, LinkShare(link_id=link.id, user_id=recipient.id, permission=permission)
    )


def share_with_team(
    db: Session, user: User, link_id: int, team_id: int, permission: SharePermission
) -> LinkShare:
    """Share with a team the user belongs to."""
    link = get_owned_link(db, user, link_id)
    team = team_service.get_team(db, user, team_id)
    return _create_share(db, LinkShare(link_id=link.id, team_id=team.id, permission=permission))


def _get_share(db: Session, user: User, link_id: int, share_id: int) -> LinkShare:
    link = get_owned_link(db, user, link_id)
    share = db.scalar(
        select(LinkShare).where(LinkShare.id == share_id, LinkShare.link_id == link.id)
    )
    if share is None:
        raise ShareNotFoundError
    return share


def update_share(
    db: Session, user: User, link_id: int, share_id: int, permission: SharePermission
) -> LinkShare:
    share = _get_share(db, user, link_id, share_id)
    share.permission = permission
    db.commit()
    return share


def delete_share(db: Session, user: User, link_id: int, share_id: int) -> None:
    db.delete(_get_share(db, user, link_id, share_id))
    db.commit()
