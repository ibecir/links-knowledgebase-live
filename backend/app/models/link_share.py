from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, Enum, ForeignKey, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.team import Team
    from app.models.user import User


class SharePermission(StrEnum):
    VIEW = "view"
    EDIT = "edit"


class LinkShare(Base):
    """A link shared with exactly one target: a user or a team."""

    __tablename__ = "link_shares"
    __table_args__ = (
        CheckConstraint("num_nonnulls(user_id, team_id) = 1", name="ck_link_shares_one_target"),
        UniqueConstraint("link_id", "user_id", name="uq_link_shares_link_id_user_id"),
        UniqueConstraint("link_id", "team_id", name="uq_link_shares_link_id_team_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    link_id: Mapped[int] = mapped_column(ForeignKey("links.id", ondelete="CASCADE"))
    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    team_id: Mapped[int | None] = mapped_column(
        ForeignKey("teams.id", ondelete="CASCADE"), index=True
    )
    permission: Mapped[SharePermission] = mapped_column(
        Enum(
            SharePermission,
            name="share_permission",
            values_callable=lambda permissions: [p.value for p in permissions],
        )
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    user: Mapped[User | None] = relationship()
    team: Mapped[Team | None] = relationship()
