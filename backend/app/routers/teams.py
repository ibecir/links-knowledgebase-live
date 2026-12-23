from fastapi import APIRouter, status

from app.dependencies import CurrentUser, DbSession
from app.schemas.common import DbId
from app.schemas.team import MemberAdd, TeamInput, TeamOut
from app.services import team_service

router = APIRouter(prefix="/teams", tags=["teams"])


@router.get("", response_model=list[TeamOut])
def list_teams(db: DbSession, user: CurrentUser) -> list[TeamOut]:
    """The teams the current user belongs to, with their members."""
    return [TeamOut.model_validate(team) for team in team_service.list_teams(db, user)]


@router.post("", response_model=TeamOut, status_code=status.HTTP_201_CREATED)
def create_team(body: TeamInput, db: DbSession, user: CurrentUser) -> TeamOut:
    return TeamOut.model_validate(team_service.create_team(db, user, body.name))


@router.patch("/{team_id}", response_model=TeamOut)
def rename_team(team_id: DbId, body: TeamInput, db: DbSession, user: CurrentUser) -> TeamOut:
    return TeamOut.model_validate(team_service.rename_team(db, user, team_id, body.name))


@router.delete("/{team_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_team(team_id: DbId, db: DbSession, user: CurrentUser) -> None:
    team_service.delete_team(db, user, team_id)


@router.post("/{team_id}/members", response_model=TeamOut, status_code=status.HTTP_201_CREATED)
def add_member(team_id: DbId, body: MemberAdd, db: DbSession, user: CurrentUser) -> TeamOut:
    """Add a member by email. Creates the user if they have never signed in."""
    return TeamOut.model_validate(team_service.add_member(db, user, team_id, body.email))


@router.delete("/{team_id}/members/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_member(team_id: DbId, user_id: DbId, db: DbSession, user: CurrentUser) -> None:
    """The owner removes a member, or a member removes themselves to leave."""
    team_service.remove_member(db, user, team_id, user_id)
