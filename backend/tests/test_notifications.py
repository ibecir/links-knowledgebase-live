import httpx2
import pytest
from pydantic import ValidationError

from app.config import Settings, get_settings
from tests.helpers import assert_error, create, create_team, share, shared_links

ALICE = "alice@example.com"
BOB = "bob@example.com"
CAROL = "carol@example.com"
WEBHOOK_URL = "http://n8n.test/webhook/share"
SECRET = "test-secret"


@pytest.fixture
def link(client, alice):
    return create(client, alice, url="https://example.com/a", title="A")


@pytest.fixture
def webhook(monkeypatch):
    """Turn notifications on and record the calls. Set `result` to make them fail."""

    class Webhook:
        def __init__(self):
            self.calls: list[dict] = []
            self.result: int | Exception = 200

        @property
        def recipients(self):
            return [call["json"]["recipients"] for call in self.calls]

    recorder = Webhook()

    def post(url, **kwargs):
        recorder.calls.append({"url": url, **kwargs})
        if isinstance(recorder.result, Exception):
            raise recorder.result
        return httpx2.Response(recorder.result, request=httpx2.Request("POST", url))

    monkeypatch.setattr(get_settings(), "n8n_share_webhook_url", WEBHOOK_URL)
    monkeypatch.setattr(get_settings(), "n8n_webhook_secret", SECRET)
    monkeypatch.setattr(httpx2, "post", post)
    return recorder


def test_sharing_with_a_person_sends_the_message_and_secret(client, alice, link, webhook):
    """Bob has never signed in."""
    share(client, alice, link, email=BOB)

    [call] = webhook.calls
    assert call["url"] == WEBHOOK_URL
    assert call["headers"] == {"X-Webhook-Secret": SECRET}
    assert call["timeout"] <= 5
    assert call["json"] == {
        "shared_by": ALICE,
        "permission": "view",
        "team": None,
        "link": {"title": "A", "url": "https://example.com/a"},
        "app_url": f"{get_settings().frontend_origin}/open",
        "recipients": [BOB],
    }


def test_app_url_follows_frontend_origin(client, alice, link, webhook, monkeypatch):
    monkeypatch.setattr(get_settings(), "frontend_origin", "https://links.example.com/")
    share(client, alice, link, email=BOB)
    assert webhook.calls[0]["json"]["app_url"] == "https://links.example.com/open"


def test_link_without_a_title(client, alice, webhook):
    link = create(client, alice, url="https://example.com/b")
    share(client, alice, link, email=BOB)
    assert webhook.calls[0]["json"]["link"] == {"title": None, "url": "https://example.com/b"}


def test_team_owner_shares_with_every_other_member(client, alice, link, webhook):
    team = create_team(client, alice, "Research", members=[CAROL, BOB])
    share(client, alice, link, team_id=team["id"], permission="edit")

    assert webhook.recipients == [[BOB, CAROL]]
    assert webhook.calls[0]["json"]["team"] == "Research"
    assert webhook.calls[0]["json"]["permission"] == "edit"


def test_team_member_shares_with_every_other_member(client, alice, bob, webhook):
    team = create_team(client, alice, members=[BOB, CAROL])
    link = create(client, bob, url="https://example.com/b")
    share(client, bob, link, team_id=team["id"])

    assert webhook.recipients == [[ALICE, CAROL]]
    assert webhook.calls[0]["json"]["shared_by"] == BOB


def test_team_without_other_members_makes_no_call(client, alice, link, webhook):
    team = create_team(client, alice)
    share(client, alice, link, team_id=team["id"])
    assert webhook.calls == []


def test_refused_shares_make_no_call(client, alice, bob, link, webhook):
    share(client, alice, link, email=BOB)
    webhook.calls.clear()
    path = f"/api/links/{link['id']}/shares"

    for headers, url, body, status_code in [
        (alice, path, {"email": ALICE}, 400),
        (bob, path, {"email": CAROL}, 403),
        (alice, "/api/links/0/shares", {"email": BOB}, 404),
        (alice, path, {"team_id": 0}, 404),
        (alice, path, {"email": BOB}, 409),
        (alice, path, {"email": "nope"}, 422),
    ]:
        assert_error(client.post(url, json=body, headers=headers), status_code)
    assert webhook.calls == []


def test_changing_or_removing_a_share_or_adding_a_member_makes_no_call(
    client, alice, link, webhook
):
    team = create_team(client, alice)
    share(client, alice, link, team_id=team["id"])
    path = f"/api/links/{link['id']}/shares/{share(client, alice, link, email=BOB)['id']}"
    webhook.calls.clear()

    assert client.patch(path, json={"permission": "edit"}, headers=alice).status_code == 200
    assert client.delete(path, headers=alice).status_code == 204
    added = client.post(
        f"/api/teams/{team['id']}/members", json={"email": CAROL}, headers=alice
    )
    assert added.status_code == 201
    assert webhook.calls == []


@pytest.mark.parametrize(
    "result",
    [httpx2.ConnectError("refused"), httpx2.ReadTimeout("slow"), httpx2.InvalidURL("bad"), 403, 500],
    ids=["unreachable", "timeout", "invalid-url", "403", "500"],
)
def test_share_is_saved_when_n8n_fails(client, alice, bob, link, webhook, caplog, result):
    webhook.result = result

    share(client, alice, link, email=BOB)  # asserts 201

    assert len(webhook.calls) == 1
    assert [item["id"] for item in shared_links(client, bob)] == [link["id"]]
    assert "Share notification was not sent" in caplog.text
    assert SECRET not in caplog.text


def test_no_call_without_a_webhook_url(client, alice, link, webhook, monkeypatch):
    monkeypatch.setattr(get_settings(), "n8n_share_webhook_url", "")
    share(client, alice, link, email=BOB)
    assert webhook.calls == []


def test_url_without_a_secret_is_refused_without_leaking_settings():
    with pytest.raises(ValidationError, match="N8N_WEBHOOK_SECRET is required") as error:
        Settings(
            n8n_share_webhook_url=WEBHOOK_URL,
            n8n_webhook_secret="",
            jwt_secret="do-not-print" * 3,
        )
    assert "do-not-print" not in str(error.value)
