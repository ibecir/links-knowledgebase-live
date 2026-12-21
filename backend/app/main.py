import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.routers import auth, health, links
from app.services.link_service import DuplicateLinkError, LinkNotFoundError

logger = logging.getLogger(__name__)

settings = get_settings()

app = FastAPI(title="Link Manager API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Keep unexpected errors JSON, like every other response."""
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


@app.exception_handler(LinkNotFoundError)
async def link_not_found_handler(request: Request, exc: LinkNotFoundError) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": "Link not found"})


@app.exception_handler(DuplicateLinkError)
async def duplicate_link_handler(request: Request, exc: DuplicateLinkError) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": "You have already saved this URL"})


app.include_router(health.router, prefix="/api")
app.include_router(auth.router, prefix="/api")
app.include_router(links.router, prefix="/api")
