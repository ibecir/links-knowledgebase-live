import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.routing import Route

from app.config import get_settings
from app.errors import SERVICE_ERRORS
from app.mcp_server import mcp_app, mcp_session_manager
from app.routers import auth, health, links, questions, shares, teams

logger = logging.getLogger(__name__)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    # The MCP app is part of this one, so its own lifespan never runs.
    async with mcp_session_manager.run():
        yield


api = FastAPI(title="Link Manager API", lifespan=lifespan)


@api.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Keep unexpected errors JSON, like every other response."""
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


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
api.include_router(questions.router, prefix="/api")

# A route for exactly /mcp. Mounted at "/", the MCP app would also answer every unknown
# path; mounted at "/mcp", it would redirect to "/mcp/".
api.router.routes.append(Route("/mcp", endpoint=mcp_app))

# Around the whole API, not added with add_middleware(): the 500 responses above are made
# outside added middleware, and without CORS headers the browser hides them from the frontend.
app = CORSMiddleware(
    api,
    allow_origins=[settings.frontend_origin],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
