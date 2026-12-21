# Import every model here so Base.metadata is complete for Alembic.
from app.models.link import Link, LinkStatus
from app.models.user import User

__all__ = ["Link", "LinkStatus", "User"]
