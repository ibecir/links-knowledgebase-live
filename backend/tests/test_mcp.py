"""The MCP server, over HTTP as a client uses it. Access must match the REST API."""

from contextlib import nullcontext
from datetime import datetime, timedelta, timezone

import jwt
import pytest
from fastapi.testclient import TestClient

from app import mcp_server
from app.config import get_settings
from app.main import app
from app.models import User
from app.services import link_service
from app.services.auth_service import create_access_token
from tests.helpers import create, create_team, share, user_id

BOB = "bob@example.com"
MCP_HEADERS = {
    "Accept": "application/json, text/event-stream",
    "MCP-Protocol-Version": "2025-06-18",
}


@pytest.fixture(scope="module")
def mcp_http():
    """The whole app with its lifespan, which can run only once per process."""
    with TestClient(app, base_url="http://localhost:8000") as test_client:
        yield test_client


@pytest.fixture(autouse=True)
def use_test_session(monkeypatch, db_session):
    monkeypatch.setattr(mcp_server, "SessionLocal", lambda: nullcontext(db_session))


def send(http, headers, method, **params):
    message = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
    return http.post("/mcp", json=message, headers=MCP_HEADERS | headers)


@pytest.fixture
def call(mcp_http):
    """Call a tool and return its structured result."""

    def _call(headers, tool, **arguments):
        response = send(mcp_http, headers, "tools/call", name=tool, arguments=arguments)
        assert response.status_code == 200, response.text
        result = response.json()["result"]
        assert not result.get("isError"), result
        return result["structuredContent"].get("result", result["structuredContent"])

    return _call


@pytest.fixture
def refused(mcp_http):
    """Call a tool that must fail, and return its message."""

    def _refused(headers, tool, **arguments):
        response = send(mcp_http, headers, "tools/call", name=tool, arguments=arguments)
        result = response.json()["result"]
        assert result["isError"] is True, result
        return result["content"][0]["text"]

    return _refused


def rest_link(client, headers, link):
    return client.get(f"/api/links/{link['id']}", headers=headers)


# --- Connection and authentication ---


def test_initialize(mcp_http, alice):
    response = send(
        mcp_http,
        alice,
        "initialize",
        protocolVersion="2025-06-18",
        capabilities={},
        clientInfo={"name": "test", "version": "1"},
    )
    assert response.status_code == 200
    assert response.json()["result"]["serverInfo"]["name"] == "Link Manager"


def test_exactly_four_tools_with_hints(mcp_http, alice):
    tools = send(mcp_http, alice, "tools/list").json()["result"]["tools"]
    hints = {tool["name"]: tool["annotations"] for tool in tools}
    assert hints.keys() == {"create_link", "read_links", "update_link", "delete_link"}
    assert hints["read_links"]["readOnlyHint"] is True
    assert hints["delete_link"]["destructiveHint"] is True
    assert hints["create_link"]["destructiveHint"] is False


def expired_token():
    past = datetime.now(timezone.utc) - timedelta(minutes=1)
    return jwt.encode({"sub": "1", "exp": past}, get_settings().jwt_secret, algorithm="HS256")


@pytest.mark.parametrize("token", [None, "not-a-token", expired_token()])
def test_refuses_missing_invalid_and_expired_tokens(mcp_http, token):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    response = send(mcp_http, headers, "tools/list")
    assert response.status_code == 401
    assert response.headers["www-authenticate"].startswith("Bearer")
    assert "resource_metadata" not in response.headers["www-authenticate"]


def test_token_of_a_user_who_no_longer_exists(refused):
    headers = {"Authorization": f"Bearer {create_access_token(2**31 - 1)}"}
    assert "Sign in again" in refused(headers, "read_links")


def test_publishes_no_oauth_metadata(mcp_http):
    for name in ("oauth-protected-resource", "oauth-protected-resource/mcp"):
        assert mcp_http.get(f"/.well-known/{name}").status_code == 404


def test_unknown_paths_stay_json(mcp_http):
    for path in ("/nothing", "/api/nothing", "/mcp/nothing"):
        response = mcp_http.get(path)
        assert response.status_code == 404
        assert response.json() == {"detail": "Not Found"}


def test_only_known_hosts_are_accepted(mcp_http, alice):
    assert send(mcp_http, alice | {"Host": "links.example.com"}, "tools/list").status_code == 421
    web_page = alice | {"Origin": "https://evil.example"}
    assert send(mcp_http, web_page, "tools/list").status_code == 403


def test_public_host_is_accepted_when_set(alice):
    with TestClient(mcp_server.create_mcp_app("links.example.com")) as http:
        for host, status in [
            ("links.example.com", 200),
            ("localhost:8000", 200),
            ("other.example.com", 421),
        ]:
            assert send(http, alice | {"Host": host}, "tools/list").status_code == status


# --- Tools ---


def test_create(client, call, alice):
    link = call(alice, "create_link", url="https://Example.com", title=" A ", description="Notes")
    assert link["url"] == "https://example.com/"
    assert (link["title"], link["description"], link["status"]) == ("A", "Notes", "pending")
    assert rest_link(client, alice, link).json()["id"] == link["id"]


def test_create_refuses_bad_input(refused, call, alice):
    call(alice, "create_link", url="https://example.com/a")
    message = refused(alice, "create_link", url="https://example.com/a")
    assert "You have already saved this URL" in message
    assert "url: " in refused(alice, "create_link", url="ftp://example.com")
    assert "title: " in refused(alice, "create_link", url="https://b.com", title="x" * 256)
    assert "url" in refused(alice, "create_link")


def test_read_lists_own_and_shared_links_newest_first(client, call, alice, bob, carol):
    first = create(client, alice, url="https://example.com/1")
    viewed = create(client, bob, url="https://example.com/2")
    edited = create(client, bob, url="https://example.com/3")
    create(client, bob, url="https://example.com/private")
    share(client, bob, viewed, email="alice@example.com")
    team = create_team(client, bob, members=["alice@example.com"])
    share(client, bob, edited, team_id=team["id"], permission="edit")

    links = call(alice, "read_links")
    assert [(link["id"], link["access"], link["owner_email"]) for link in links] == [
        (edited["id"], "edit", BOB),
        (viewed["id"], "view", BOB),
        (first["id"], "owner", "alice@example.com"),
    ]
    assert call(carol, "read_links") == []


def test_read_one_link(client, call, refused, alice, bob):
    link = create(client, alice, url="https://example.com/1")
    create(client, alice, url="https://example.com/2")
    assert [found["id"] for found in call(alice, "read_links", link_id=link["id"])] == [link["id"]]
    assert "Link not found" in refused(bob, "read_links", link_id=link["id"])


def test_update_changes_only_what_is_sent(client, call, alice):
    link = create(client, alice, url="https://example.com/1", title="A", description="Notes")
    updated = call(alice, "update_link", link_id=link["id"], title="B")
    assert (updated["title"], updated["description"]) == ("B", "Notes")
    assert updated["url"] == link["url"]

    updated = call(alice, "update_link", link_id=link["id"], description="")
    assert (updated["title"], updated["description"]) == ("B", None)


def test_update_refuses_bad_input(client, refused, alice):
    link = create(client, alice, url="https://example.com/1")
    create(client, alice, url="https://example.com/2")
    message = refused(alice, "update_link", link_id=link["id"], url="https://example.com/2")
    assert "You have already saved this URL" in message
    assert "url: " in refused(alice, "update_link", link_id=link["id"], url="nope")
    assert "link_id" in refused(alice, "update_link", link_id=2**31, title="B")


def test_delete(client, call, alice):
    link = create(client, alice, url="https://example.com/1")
    assert call(alice, "delete_link", link_id=link["id"]) == f"Link {link['id']} was deleted"
    assert rest_link(client, alice, link).status_code == 404


def test_access_rules_for_shared_links(client, call, refused, alice, bob, carol):
    link = create(client, alice, url="https://example.com/1", title="A")
    grant = share(client, alice, link, email=BOB)

    forbidden = "You do not have permission"
    assert forbidden in refused(bob, "update_link", link_id=link["id"], title="B")
    assert forbidden in refused(bob, "delete_link", link_id=link["id"])
    for tool in ("update_link", "delete_link"):
        assert "Link not found" in refused(carol, tool, link_id=link["id"])

    client.patch(
        f"/api/links/{link['id']}/shares/{grant['id']}", json={"permission": "edit"}, headers=alice
    )
    assert call(bob, "update_link", link_id=link["id"], title="B")["title"] == "B"
    assert forbidden in refused(bob, "delete_link", link_id=link["id"])
    assert rest_link(client, alice, link).json()["title"] == "B"


def test_links_belong_to_the_token_of_each_request(client, call, db_session, alice, bob):
    link = call(alice, "create_link", url="https://example.com/1")
    assert call(bob, "read_links") == []
    owner = db_session.get(User, user_id(client, alice))
    assert [found.id for found in link_service.list_links(db_session, owner)] == [link["id"]]


def test_unexpected_errors_reveal_nothing(refused, alice, monkeypatch):
    def fail(*args):
        raise RuntimeError("secret database detail")

    monkeypatch.setattr(link_service, "list_links", fail)
    assert "secret" not in refused(alice, "read_links")
