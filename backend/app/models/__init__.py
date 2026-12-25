# Import every model here so Base.metadata is complete for Alembic.
from app.models.link import Link, LinkHealth, LinkStatus
from app.models.link_embedding import LinkEmbedding
from app.models.link_share import LinkShare, SharePermission
from app.models.team import Team, TeamMember
from app.models.user import User

__all__ = [
    "Link",
    "LinkEmbedding",
    "LinkHealth",
    "LinkShare",
    "LinkStatus",
    "SharePermission",
    "Team",
    "TeamMember",
    "User",
]
