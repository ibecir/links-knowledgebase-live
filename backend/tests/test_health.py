from fastapi.testclient import TestClient

from app.config import get_settings
from app.main import app
from app.services import link_service


def test_health_returns_ok(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_unexpected_error_is_json_the_frontend_may_read(client, alice, monkeypatch):
    """Without the CORS header the browser hides the response from the frontend."""

    def fail(*args):
        raise RuntimeError("secret detail")

    monkeypatch.setattr(link_service, "list_links", fail)
    origin = get_settings().frontend_origin
    quiet_client = TestClient(app, raise_server_exceptions=False)

    response = quiet_client.get("/api/links", headers={**alice, "Origin": origin})

    assert response.status_code == 500
    assert response.json() == {"detail": "Internal server error"}
    assert response.headers["access-control-allow-origin"] == origin
