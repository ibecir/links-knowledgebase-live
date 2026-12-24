from fastapi import APIRouter, status

from app.dependencies import CurrentUser, DbSession
from app.schemas.common import DbId
from app.schemas.link import AnswerOut, LinkCreate, LinkOut, LinkReplace, LinkUpdate, Question
from app.services import link_service, rag_service

router = APIRouter(prefix="/links", tags=["links"])


@router.get("")
def list_links(db: DbSession, user: CurrentUser) -> list[LinkOut]:
    """The current user's links, newest first."""
    return [LinkOut.model_validate(link) for link in link_service.list_links(db, user)]


@router.post("", status_code=status.HTTP_201_CREATED)
def create_link(body: LinkCreate, db: DbSession, user: CurrentUser) -> LinkOut:
    link = link_service.create_link(db, user, **body.model_dump(mode="json"))
    return LinkOut.model_validate(link)


@router.get("/{link_id}")
def get_link(link_id: DbId, db: DbSession, user: CurrentUser) -> LinkOut:
    return LinkOut.model_validate(link_service.get_link(db, user, link_id))


@router.put("/{link_id}")
def replace_link(link_id: DbId, body: LinkReplace, db: DbSession, user: CurrentUser) -> LinkOut:
    """Replace url, title and description. Omitted title/description become null."""
    link = link_service.update_link(db, user, link_id, body.model_dump(mode="json"))
    return LinkOut.model_validate(link)


@router.patch("/{link_id}")
def update_link(link_id: DbId, body: LinkUpdate, db: DbSession, user: CurrentUser) -> LinkOut:
    """Change only the fields that are sent."""
    changes = body.model_dump(mode="json", exclude_unset=True)
    link = link_service.update_link(db, user, link_id, changes)
    return LinkOut.model_validate(link)


@router.delete("/{link_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_link(link_id: DbId, db: DbSession, user: CurrentUser) -> None:
    link_service.delete_link(db, user, link_id)


@router.post("/ask")
def ask(body: Question, db: DbSession, user: CurrentUser) -> AnswerOut:
    """Answer a question from the content of the user's own ingested links."""
    answer, links = rag_service.ask(db, user, body.question)
    return AnswerOut(answer=answer, sources=[LinkOut.model_validate(link) for link in links])


@router.post("/{link_id}/ingest")
def ingest_link(link_id: DbId, db: DbSession, user: CurrentUser) -> LinkOut:
    """Read the link's page into the knowledge base. `status` becomes `ingested` or `failed`."""
    return LinkOut.model_validate(rag_service.ingest_link(db, user, link_id))
