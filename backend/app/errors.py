"""What each service exception means to a client, for the API and the MCP server."""

from app.services import link_service, rag_service, share_service, team_service

# Service exceptions with the status code and message each one becomes.
SERVICE_ERRORS: dict[type[Exception], tuple[int, str]] = {
    link_service.LinkNotFoundError: (404, "Link not found"),
    link_service.LinkForbiddenError: (403, "You do not have permission to do this with this link"),
    link_service.DuplicateLinkError: (409, "You have already saved this URL"),
    link_service.OwnerDuplicateLinkError: (409, "The link's owner has already saved this URL"),
    rag_service.OllamaError: (
        503,
        "The local AI models are not available. Check that Ollama is running and has them",
    ),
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
