# Import every model here so Base.metadata is complete for Alembic.
from app.models.link import Link, LinkChunk, LinkHealth, LinkStatus
from app.models.link_share import LinkShare, SharePermission
from app.models.team import Team, TeamMember
from app.models.user import User

__all__ = [
    "Link",
    "LinkChunk",
    "LinkHealth",
    "LinkShare",
    "LinkStatus",
    "SharePermission",
    "Team",
    "TeamMember",
    "User",
]
