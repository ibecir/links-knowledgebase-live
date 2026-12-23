from fastapi import APIRouter, BackgroundTasks, status

from app.dependencies import CurrentUser, DbSession
from app.schemas.common import DbId
from app.schemas.link import LinkOut
from app.schemas.share import SharedLinkOut, ShareCreate, ShareOut, ShareUpdate
from app.services import notification_service, share_service

router = APIRouter(prefix="/links", tags=["sharing"])


@router.get("/shared", response_model=list[SharedLinkOut])
def list_shared_links(db: DbSession, user: CurrentUser) -> list[SharedLinkOut]:
    """Links other users shared with the current user, newest first."""
    return [
        SharedLinkOut(
            **LinkOut.model_validate(item.link).model_dump(),
            owner_email=item.owner_email,
            permission=item.permission,
            shared_directly=item.shared_directly,
            teams=item.teams,
        )
        for item in share_service.list_shared_links(db, user)
    ]


@router.get("/{link_id}/shares", response_model=list[ShareOut])
def list_shares(link_id: DbId, db: DbSession, user: CurrentUser) -> list[ShareOut]:
    return [ShareOut.model_validate(s) for s in share_service.list_shares(db, user, link_id)]


@router.post("/{link_id}/shares", response_model=ShareOut, status_code=status.HTTP_201_CREATED)
def create_share(
    link_id: DbId,
    body: ShareCreate,
    db: DbSession,
    user: CurrentUser,
    background_tasks: BackgroundTasks,
) -> ShareOut:
    """Share with a user (by email) or a team. Creates the user if they have never signed in.

    Recipients are told by email after the response, when notifications are configured.
    """
    if body.team_id is not None:
        share = share_service.share_with_team(db, user, link_id, body.team_id, body.permission)
    else:
        share = share_service.share_with_user(db, user, link_id, body.email, body.permission)
    message = notification_service.build_share_message(db, user, share)
    if message is not None:
        background_tasks.add_task(notification_service.send_share_message, message)
    return ShareOut.model_validate(share)


@router.patch("/{link_id}/shares/{share_id}", response_model=ShareOut)
def update_share(
    link_id: DbId, share_id: DbId, body: ShareUpdate, db: DbSession, user: CurrentUser
) -> ShareOut:
    share = share_service.update_share(db, user, link_id, share_id, body.permission)
    return ShareOut.model_validate(share)


@router.delete("/{link_id}/shares/{share_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_share(link_id: DbId, share_id: DbId, db: DbSession, user: CurrentUser) -> None:
    share_service.delete_share(db, user, link_id, share_id)
