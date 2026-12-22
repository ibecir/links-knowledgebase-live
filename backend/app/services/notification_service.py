"""Tells people by email that a link was shared with them, through an n8n webhook.

Sharing never depends on this: failures are logged and nothing is retried.
"""

import logging
from typing import Any

import httpx2
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import Link, LinkShare, TeamMember, User

logger = logging.getLogger(__name__)

TIMEOUT_SECONDS = 5


def build_share_message(db: Session, user: User, share: LinkShare) -> dict[str, Any] | None:
    """The webhook message for a link `user` just shared, or None if nobody is to be told."""
    settings = get_settings()
    if not settings.n8n_share_webhook_url:
        return None

    if share.team is not None:
        recipients = db.scalars(
            select(User.email)
            .join(TeamMember, TeamMember.user_id == User.id)
            .where(TeamMember.team_id == share.team_id, User.id != user.id)
            .order_by(User.email)
        ).all()
    else:
        recipients = [share.user.email]
    if not recipients:
        return None

    link = db.get_one(Link, share.link_id)
    return {
        "shared_by": user.email,
        "permission": share.permission.value,
        "team": share.team.name if share.team is not None else None,
        "link": {"title": link.title, "url": link.url},
        "app_url": f"{settings.frontend_origin.rstrip('/')}/shared",
        "recipients": list(recipients),
    }


def send_share_message(message: dict[str, Any]) -> None:
    settings = get_settings()
    try:
        httpx2.post(
            settings.n8n_share_webhook_url,
            json=message,
            headers={"X-Webhook-Secret": settings.n8n_webhook_secret},
            timeout=TIMEOUT_SECONDS,
        ).raise_for_status()
    except (httpx2.HTTPError, httpx2.InvalidURL) as exc:
        logger.warning("Share notification was not sent: %s: %s", type(exc).__name__, exc)
