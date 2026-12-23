import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import make_url

from app.config import BACKEND_DIR, get_settings


@pytest.fixture
def config():
    """Without a URL, so env.py takes it from the settings."""
    return Config(str(BACKEND_DIR / "alembic.ini"))


def test_models_match_the_migrations(config):
    command.check(config)  # raises when a migration is missing


def test_database_url_may_contain_a_percent_sign(config, monkeypatch):
    """As in an escaped password, e.g. p%40ss."""
    url = make_url(get_settings().database_url).update_query_dict({"application_name": "a b%c"})
    url = url.render_as_string(hide_password=False)
    assert "%" in url
    monkeypatch.setattr(get_settings(), "database_url", url)

    command.current(config)
