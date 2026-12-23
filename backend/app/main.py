import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.routers import auth, health, links, shares, teams
from app.services import link_service, share_service, team_service

logger = logging.getLogger(__name__)

settings = get_settings()

api = FastAPI(title="Link Manager API")


@api.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Keep unexpected errors JSON, like every other response."""
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


# Service exceptions and the response each one becomes.
SERVICE_ERRORS: dict[type[Exception], tuple[int, str]] = {
    link_service.LinkNotFoundError: (404, "Link not found"),
    link_service.LinkForbiddenError: (403, "You do not have permission to do this with this link"),
    link_service.DuplicateLinkError: (409, "You have already saved this URL"),
    link_service.OwnerDuplicateLinkError: (409, "The link's owner has already saved this URL"),
    share_service.ShareNotFoundError: (404, "Share not found"),
    share_service.AlreadySharedError: (409, "The link is already shared with them"),
    share_service.ShareWithSelfError: (400, "You cannot share a link with yourself"),
    team_service.TeamNotFoundError: (404, "Team not found"),
    team_service.NotTeamOwnerError: (403, "Only the team's owner can do this"),
    team_service.DuplicateTeamError: (409, "You already have a team with this name"),
    team_service.MemberNotFoundError: (404, "Member not found"),
    team_service.AlreadyMemberError: (409, "This person is already in the team"),
    team_service.OwnerCannotLeaveError: (
        400,
        "The owner cannot leave the team. Delete the team instead",
    ),
}


async def service_error_handler(request: Request, exc: Exception) -> JSONResponse:
    status_code, detail = SERVICE_ERRORS[type(exc)]
    return JSONResponse(status_code=status_code, content={"detail": detail})


for error in SERVICE_ERRORS:
    api.add_exception_handler(error, service_error_handler)


api.include_router(health.router, prefix="/api")
api.include_router(auth.router, prefix="/api")
# Before links, so /links/shared is not read as a link id.
api.include_router(shares.router, prefix="/api")
api.include_router(links.router, prefix="/api")
api.include_router(teams.router, prefix="/api")

# Around the whole API, not added with add_middleware(): the 500 responses above are made
# outside added middleware, and without CORS headers the browser hides them from the frontend.
app = CORSMiddleware(
    api,
    allow_origins=[settings.frontend_origin],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
