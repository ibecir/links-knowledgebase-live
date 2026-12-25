"""Test setup: run the app against TEST_DATABASE_URL and roll back every test.

The schema comes only from Alembic migrations. Each test runs inside an outer
transaction; the app's session uses SAVEPOINTs, so its commits are undone at teardown.
"""

import os

import pytest

from app.config import BACKEND_DIR, Settings, get_settings

_settings = Settings()
if not _settings.test_database_url:
    raise RuntimeError("TEST_DATABASE_URL is not set (see backend/.env.example).")
if _settings.test_database_url == _settings.database_url:
    raise RuntimeError("TEST_DATABASE_URL must point to a different database than DATABASE_URL.")

# Must happen before app.database is imported, so the engine targets the test DB.
os.environ["DATABASE_URL"] = _settings.test_database_url
# Tests must never send real emails, whatever backend/.env says.
os.environ["N8N_SHARE_WEBHOOK_URL"] = ""
os.environ["MCP_PUBLIC_HOST"] = ""
# Nor call the real AI models. Tests that need them use a fake (tests/test_rag.py).
os.environ["OPENROUTER_API_KEY"] = ""
get_settings.cache_clear()

from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from app.database import engine, get_db  # noqa: E402
from app.main import api, app  # noqa: E402
from tests.helpers import auth_header  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def migrated_database() -> None:
    config = Config(str(BACKEND_DIR / "alembic.ini"))
    config.set_main_option("sqlalchemy.url", _settings.test_database_url.replace("%", "%%"))
    command.upgrade(config, "head")


@pytest.fixture
def db_session():
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(
        bind=connection, join_transaction_mode="create_savepoint", expire_on_commit=False
    )
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def client(db_session):
    api.dependency_overrides[get_db] = lambda: db_session
    try:
        # Without "with", so the app's lifespan does not run: the MCP server in it can start
        # only once per process. Only the MCP tests need it (tests/test_mcp.py).
        yield TestClient(app)
    finally:
        api.dependency_overrides.clear()


@pytest.fixture
def alice(client):
    return auth_header(client, "alice@example.com")


@pytest.fixture
def bob(client):
    return auth_header(client, "bob@example.com")


@pytest.fixture
def carol(client):
    return auth_header(client, "carol@example.com")
