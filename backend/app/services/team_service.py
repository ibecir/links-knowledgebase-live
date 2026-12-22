"""Business logic for teams. Every function acts on behalf of one user.

The owner is also stored as a member, so "is a member" covers both.
"""

from collections.abc import Sequence

from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.models import Link, LinkShare, Team, TeamMember, User
from app.services import auth_service


class TeamNotFoundError(Exception):
    """The team does not exist, or the user is not a member of it."""


class NotTeamOwnerError(Exception):
    """The user is a member, but only the owner may do this."""


class DuplicateTeamError(Exception):
    """The user already has a team with this name."""


class MemberNotFoundError(Exception):
    """This user is not a member of the team."""


class AlreadyMemberError(Exception):
    """This user is already a member of the team."""


class OwnerCannotLeaveError(Exception):
    """A team always has its owner as a member."""


def list_teams(db: Session, user: User) -> Sequence[Team]:
    """The teams the user belongs to, with their members."""
    query = (
        select(Team)
        .join(TeamMember, TeamMember.team_id == Team.id)
        .where(TeamMember.user_id == user.id)
        .order_by(Team.name, Team.id)
        .options(selectinload(Team.members))
        .execution_options(populate_existing=True)
    )
    return db.scalars(query).all()


def get_team(db: Session, user: User, team_id: int) -> Team:
    team = db.scalar(
        select(Team)
        .join(TeamMember, TeamMember.team_id == Team.id)
        .where(Team.id == team_id, TeamMember.user_id == user.id)
    )
    if team is None:
        raise TeamNotFoundError
    return team


def _get_owned_team(db: Session, user: User, team_id: int) -> Team:
    team = get_team(db, user, team_id)
    if team.owner_id != user.id:
        raise NotTeamOwnerError
    return team


def create_team(db: Session, user: User, name: str) -> Team:
    team = Team(owner_id=user.id, name=name)
    db.add(team)
    try:
        db.flush()
        db.add(TeamMember(team_id=team.id, user_id=user.id))
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise DuplicateTeamError from exc
    db.refresh(team, ["members"])
    return team


def rename_team(db: Session, user: User, team_id: int, name: str) -> Team:
    team = _get_owned_team(db, user, team_id)
    team.name = name
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise DuplicateTeamError from exc
    db.refresh(team, ["members"])
    return team


def delete_team(db: Session, user: User, team_id: int) -> None:
    """Delete the team. The database also deletes its memberships and shares."""
    db.delete(_get_owned_team(db, user, team_id))
    db.commit()


def add_member(db: Session, user: User, team_id: int, email: str) -> Team:
    """Add a member, creating the user if this email has never signed in."""
    team = _get_owned_team(db, user, team_id)
    member = auth_service.get_or_create_user(db, email)
    if db.get(TeamMember, (team.id, member.id), populate_existing=True) is not None:
        raise AlreadyMemberError
    db.add(TeamMember(team_id=team.id, user_id=member.id))
    try:
        db.commit()
    except IntegrityError as exc:
        # Another request added the same member concurrently.
        db.rollback()
        raise AlreadyMemberError from exc
    db.refresh(team, ["members"])
    return team


def remove_member(db: Session, user: User, team_id: int, member_id: int) -> None:
    """The owner removes a member, or a member leaves.

    The member's own links stop being shared with the team.
    """
    team = get_team(db, user, team_id)
    if user.id not in (team.owner_id, member_id):
        raise NotTeamOwnerError
    if member_id == team.owner_id:
        raise OwnerCannotLeaveError

    removed = db.execute(
        delete(TeamMember).where(TeamMember.team_id == team.id, TeamMember.user_id == member_id)
    )
    if removed.rowcount == 0:
        raise MemberNotFoundError
    member_links = select(Link.id).where(Link.user_id == member_id)
    db.execute(
        delete(LinkShare).where(LinkShare.team_id == team.id, LinkShare.link_id.in_(member_links))
    )
    db.commit()
