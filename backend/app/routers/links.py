from fastapi import APIRouter, status

from app.dependencies import CurrentUser, DbSession
from app.schemas.common import DbId
from app.schemas.link import LinkCreate, LinkOut, LinkReplace, LinkUpdate
from app.services import link_service

router = APIRouter(prefix="/links", tags=["links"])


@router.get("", response_model=list[LinkOut])
def list_links(db: DbSession, user: CurrentUser) -> list[LinkOut]:
    """The current user's links, newest first."""
    return [LinkOut.model_validate(link) for link in link_service.list_links(db, user)]


@router.post("", response_model=LinkOut, status_code=status.HTTP_201_CREATED)
def create_link(body: LinkCreate, db: DbSession, user: CurrentUser) -> LinkOut:
    link = link_service.create_link(db, user, **body.model_dump(mode="json"))
    return LinkOut.model_validate(link)


@router.get("/{link_id}", response_model=LinkOut)
def get_link(link_id: DbId, db: DbSession, user: CurrentUser) -> LinkOut:
    return LinkOut.model_validate(link_service.get_link(db, user, link_id))


@router.put("/{link_id}", response_model=LinkOut)
def replace_link(link_id: DbId, body: LinkReplace, db: DbSession, user: CurrentUser) -> LinkOut:
    """Replace url, title and description. Omitted title/description become null."""
    link = link_service.update_link(db, user, link_id, body.model_dump(mode="json"))
    return LinkOut.model_validate(link)


@router.patch("/{link_id}", response_model=LinkOut)
def update_link(link_id: DbId, body: LinkUpdate, db: DbSession, user: CurrentUser) -> LinkOut:
    """Change only the fields that are sent."""
    changes = body.model_dump(mode="json", exclude_unset=True)
    link = link_service.update_link(db, user, link_id, changes)
    return LinkOut.model_validate(link)


@router.delete("/{link_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_link(link_id: DbId, db: DbSession, user: CurrentUser) -> None:
    link_service.delete_link(db, user, link_id)
