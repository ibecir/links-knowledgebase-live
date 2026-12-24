from fastapi import APIRouter

from app.dependencies import CurrentUser, DbSession
from app.schemas.question import AnswerOut, QuestionIn, SourceOut
from app.services import rag_service

router = APIRouter(prefix="/questions", tags=["questions"])


@router.post("")
def ask_question(body: QuestionIn, db: DbSession, user: CurrentUser) -> AnswerOut:
    """Answer a question from the content of the user's own links."""
    answer, links = rag_service.answer_question(db, user, body.question)
    return AnswerOut(answer=answer, sources=[SourceOut.model_validate(link) for link in links])
