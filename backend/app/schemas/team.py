from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

from app.schemas.auth import NormalizedEmail
from app.schemas.common import NoNul

TeamName = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100), NoNul
]


class TeamInput(BaseModel):
    """Body for creating and renaming a team."""

    model_config = ConfigDict(extra="forbid")

    name: TeamName


class MemberAdd(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: NormalizedEmail


class UserRef(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str


class TeamOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    owner_id: int
    members: list[UserRef]
    created_at: datetime
