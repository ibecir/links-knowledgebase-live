from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, BeforeValidator, ConfigDict, HttpUrl, StringConstraints, field_validator

from app.models import LinkHealth, LinkStatus
from app.schemas.common import NoNul


def _blank_to_none(value: object) -> object:
    """Trim text; an empty or whitespace-only value means "no value"."""
    if isinstance(value, str):
        return value.strip() or None
    return value


Title = Annotated[
    Annotated[str, StringConstraints(max_length=255), NoNul] | None, BeforeValidator(_blank_to_none)
]
Description = Annotated[
    Annotated[str, StringConstraints(max_length=2000), NoNul] | None, BeforeValidator(_blank_to_none)
]


class _LinkInput(BaseModel):
    # Clients may only send url/title/description; `status` and `health` are not theirs to set.
    model_config = ConfigDict(extra="forbid")


class LinkCreate(_LinkInput):
    url: HttpUrl
    title: Title = None
    description: Description = None


class LinkReplace(LinkCreate):
    """PUT body: replaces every editable field. Omitted title/description become null."""


class LinkUpdate(_LinkInput):
    """PATCH body: only the fields sent are changed."""

    url: HttpUrl | None = None
    title: Title = None
    description: Description = None

    @field_validator("url", mode="before")
    @classmethod
    def url_not_null(cls, value: object) -> object:
        if value is None:
            raise ValueError("url cannot be null")
        return value


class LinkOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    url: str
    title: str | None
    description: str | None
    status: LinkStatus
    health: LinkHealth
    health_detail: str | None
    health_checked_at: datetime | None
    created_at: datetime
    updated_at: datetime


class AccessibleLinkOut(LinkOut):
    """A link the user owns or that is shared with them, and what they may do with it."""

    access: Literal["owner", "edit", "view"]
    owner_email: str


class Question(BaseModel):
    question: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500), NoNul
    ]


class AnswerOut(BaseModel):
    """An answer from the user's own links. [1] in the text is the first source."""

    answer: str
    sources: list[LinkOut]
