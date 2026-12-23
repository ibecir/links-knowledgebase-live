from datetime import datetime
from typing import Self

from pydantic import BaseModel, ConfigDict, model_validator

from app.models import SharePermission
from app.schemas.auth import NormalizedEmail
from app.schemas.common import DbId
from app.schemas.link import LinkOut
from app.schemas.team import UserRef


class ShareCreate(BaseModel):
    """Share with one target: a user (by email) or a team."""

    model_config = ConfigDict(extra="forbid")

    email: NormalizedEmail | None = None
    team_id: DbId | None = None
    permission: SharePermission = SharePermission.VIEW

    @model_validator(mode="after")
    def exactly_one_target(self) -> Self:
        if (self.email is None) == (self.team_id is None):
            raise ValueError("Send either email or team_id")
        return self


class ShareUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    permission: SharePermission


class TeamRef(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class ShareOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    permission: SharePermission
    user: UserRef | None
    team: TeamRef | None
    created_at: datetime


class SharedLinkOut(LinkOut):
    """A link shared with the current user, and how it reached them."""

    owner_email: str
    permission: SharePermission
    shared_directly: bool
    teams: list[str]
