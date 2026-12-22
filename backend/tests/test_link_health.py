from datetime import datetime, timezone

import pytest

from app.models import Link, LinkHealth
from tests.helpers import create, share, shared_links


@pytest.fixture
def broken(client, db_session, alice):
    """A link the n8n scan has marked as broken."""
    link = create(client, alice, url="https://example.com/gone", title="Gone")
    row = db_session.get(Link, link["id"])
    row.health = LinkHealth.BROKEN
    row.health_detail = "404 Not Found"
    row.health_checked_at = datetime.now(timezone.utc)
    db_session.commit()
    db_session.expire_all()  # read the time back as the database returns it
    return client.get(f"/api/links/{link['id']}", headers=alice).json()


def health(link):
    return link["health"], link["health_detail"], link["health_checked_at"]


def test_new_link_is_unchecked(client, alice):
    assert health(create(client, alice, url="https://example.com")) == ("unchecked", None, None)


def test_health_is_returned_to_owner_and_recipient(client, alice, bob, broken):
    share(client, alice, broken, email="bob@example.com")

    [shared] = shared_links(client, bob)
    assert health(broken)[:2] == ("broken", "404 Not Found")
    assert broken["health_checked_at"]
    assert health(shared) == health(broken)


@pytest.mark.parametrize(
    "field", [{"health": "ok"}, {"health_detail": "x"}, {"health_checked_at": None}]
)
def test_clients_cannot_set_health(client, alice, broken, field):
    url = f"/api/links/{broken['id']}"
    assert client.patch(url, json=field, headers=alice).status_code == 422
    assert client.put(url, json={"url": broken["url"], **field}, headers=alice).status_code == 422
    body = {"url": "https://example.com/new", **field}
    assert client.post("/api/links", json=body, headers=alice).status_code == 422


def test_changing_the_url_resets_health(client, alice, broken):
    body = {"url": "https://example.com/fixed"}
    patched = client.patch(f"/api/links/{broken['id']}", json=body, headers=alice).json()
    assert health(patched) == ("unchecked", None, None)


def test_other_changes_keep_health(client, alice, broken):
    body = {"url": broken["url"], "title": "New"}
    patched = client.patch(f"/api/links/{broken['id']}", json=body, headers=alice).json()
    assert patched["title"] == "New"
    assert health(patched) == health(broken)
