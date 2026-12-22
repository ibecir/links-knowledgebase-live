import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.models import LinkShare, SharePermission, User
from tests.helpers import (
    assert_error,
    auth_header,
    create,
    create_team,
    share,
    shared_links,
    user_id,
)

BOB = "bob@example.com"
CAROL = "carol@example.com"


@pytest.fixture
def link(client, alice):
    return create(client, alice, url="https://example.com/a", title="A", description="Notes")


def get_status(client, headers, link):
    return client.get(f"/api/links/{link['id']}", headers=headers).status_code


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("GET", "/api/links/shared"),
        ("GET", "/api/links/1/shares"),
        ("POST", "/api/links/1/shares"),
        ("PATCH", "/api/links/1/shares/1"),
        ("DELETE", "/api/links/1/shares/1"),
    ],
)
def test_every_endpoint_requires_a_token(client, method, path):
    assert_error(client.request(method, path), 401)


# ---------- sharing and listing ----------

def test_share_with_several_users_and_teams(client, alice, link):
    one = create_team(client, alice, "One")
    two = create_team(client, alice, "Two")

    shares = [
        share(client, alice, link, email=" BOB@example.com "),
        share(client, alice, link, email=CAROL, permission="edit"),
        share(client, alice, link, team_id=one["id"]),
        share(client, alice, link, team_id=two["id"], permission="edit"),
    ]

    assert shares[0]["user"]["email"] == BOB
    assert shares[0]["team"] is None
    assert shares[2]["user"] is None
    assert shares[2]["team"] == {"id": one["id"], "name": "One"}
    assert [s["permission"] for s in shares] == ["view", "edit", "view", "edit"]
    listed = client.get(f"/api/links/{link['id']}/shares", headers=alice)
    assert listed.status_code == 200
    assert listed.json() == shares


def test_recipient_sees_link_and_how_it_was_shared(client, alice, bob, link):
    share(client, alice, link, email=BOB)

    assert shared_links(client, bob) == [
        {
            **link,
            "owner_email": "alice@example.com",
            "permission": "view",
            "shared_directly": True,
            "teams": [],
        }
    ]
    assert client.get("/api/links", headers=bob).json() == []


def test_link_shared_several_ways_is_listed_once_with_strongest_permission(
    client, alice, bob, link
):
    for name, permission in [("B team", "edit"), ("A team", "view")]:
        team = create_team(client, alice, name, members=[BOB])
        share(client, alice, link, team_id=team["id"], permission=permission)
    share(client, alice, link, email=BOB, permission="view")

    [shared] = shared_links(client, bob)
    assert shared["permission"] == "edit"
    assert shared["shared_directly"] is True
    assert shared["teams"] == ["A team", "B team"]
    # The owner is in both teams, but the link is not "shared with" them.
    assert shared_links(client, alice) == []


def test_shared_links_are_newest_first(client, alice, bob, link):
    newer = create(client, alice, url="https://example.com/b")
    share(client, alice, newer, email=BOB)
    share(client, alice, link, email=BOB)

    assert [s["id"] for s in shared_links(client, bob)] == [newer["id"], link["id"]]


def test_any_member_can_share_with_team_but_others_cannot(client, alice, bob, carol, link):
    team = create_team(client, alice, members=[BOB])
    bobs = create(client, bob, url="https://example.com/bob")
    carols = create(client, carol, url="https://example.com/carol")

    share(client, bob, bobs, team_id=team["id"])
    response = client.post(
        f"/api/links/{carols['id']}/shares", json={"team_id": team["id"]}, headers=carol
    )

    assert_error(response, 404)
    assert [s["id"] for s in shared_links(client, alice)] == [bobs["id"]]


def test_unknown_email_sees_link_on_first_login(client, alice, link):
    share(client, alice, link, email="new@example.com")

    [shared] = shared_links(client, auth_header(client, "new@example.com"))
    assert shared["id"] == link["id"]


# ---------- permissions ----------

def test_view_share_can_only_read(client, alice, bob, link):
    share(client, alice, link, email=BOB, permission="view")
    url = f"/api/links/{link['id']}"

    assert client.get(url, headers=bob).json() == link
    assert_error(client.patch(url, json={"title": "X"}, headers=bob), 403)
    assert_error(client.put(url, json={"url": link["url"]}, headers=bob), 403)
    assert client.get(url, headers=alice).json() == link


def test_edit_share_can_update(client, alice, bob, link):
    team = create_team(client, alice, members=[BOB])
    share(client, alice, link, team_id=team["id"], permission="edit")
    url = f"/api/links/{link['id']}"

    patched = client.patch(url, json={"title": "Bob's title"}, headers=bob)
    assert patched.status_code == 200
    assert client.get(url, headers=alice).json()["title"] == "Bob's title"
    replaced = client.put(url, json={"url": "https://example.com/new"}, headers=bob)
    assert replaced.status_code == 200
    # Still the owner's link.
    assert [x["id"] for x in client.get("/api/links", headers=alice).json()] == [link["id"]]


@pytest.mark.parametrize(("permission", "expected"), [("view", 403), ("edit", 403), (None, 404)])
def test_only_the_owner_deletes_and_manages_shares(
    client, db_session, alice, bob, link, permission, expected
):
    existing = share(client, alice, link, email=CAROL)
    if permission:
        share(client, alice, link, email=BOB, permission=permission)
    url = f"/api/links/{link['id']}"
    share_url = f"{url}/shares/{existing['id']}"

    assert_error(client.delete(url, headers=bob), expected)
    assert_error(client.get(f"{url}/shares", headers=bob), expected)
    new = {"email": "new@example.com"}
    assert_error(client.post(f"{url}/shares", json=new, headers=bob), expected)
    assert_error(client.patch(share_url, json={"permission": "edit"}, headers=bob), expected)
    assert_error(client.delete(share_url, headers=bob), expected)

    assert client.get(f"{url}/shares", headers=alice).json()[0] == existing
    # A refused request does not create the user.
    assert db_session.scalar(select(User).where(User.email == "new@example.com")) is None


def test_editor_gets_own_message_for_a_url_the_owner_already_has(client, alice, bob, link):
    create(client, alice, url="https://example.com/b")
    share(client, alice, link, email=BOB, permission="edit")
    url = f"/api/links/{link['id']}"
    body = {"url": "https://example.com/b"}

    editor = client.patch(url, json=body, headers=bob)
    owner = client.patch(url, json=body, headers=alice)

    assert_error(editor, 409)
    assert editor.json()["detail"] == "The link's owner has already saved this URL"
    assert_error(owner, 409)
    assert owner.json()["detail"] == "You have already saved this URL"


def test_editor_may_use_a_url_they_saved_themselves(client, alice, bob, link):
    create(client, bob, url="https://example.com/b")
    share(client, alice, link, email=BOB, permission="edit")

    response = client.patch(
        f"/api/links/{link['id']}", json={"url": "https://example.com/b"}, headers=bob
    )
    assert response.status_code == 200


# ---------- changing and ending access ----------

def test_change_permission_and_stop_sharing(client, alice, bob, link):
    created = share(client, alice, link, email=BOB)
    url = f"/api/links/{link['id']}/shares/{created['id']}"

    changed = client.patch(url, json={"permission": "edit"}, headers=alice)
    assert changed.status_code == 200
    assert changed.json() == {**created, "permission": "edit"}
    assert shared_links(client, bob)[0]["permission"] == "edit"

    assert client.delete(url, headers=alice).status_code == 204
    assert shared_links(client, bob) == []
    assert get_status(client, bob, link) == 404
    assert_error(client.delete(url, headers=alice), 404)


def test_share_id_must_belong_to_the_link(client, alice, link):
    other = create(client, alice, url="https://example.com/b")
    created = share(client, alice, link, email=BOB)

    assert_error(
        client.delete(f"/api/links/{other['id']}/shares/{created['id']}", headers=alice), 404
    )


@pytest.mark.parametrize("who", ["owner removes", "member leaves"])
def test_leaving_a_team_ends_sharing_both_ways(client, alice, bob, carol, link, who):
    team = create_team(client, alice, members=[BOB, CAROL])
    bobs = create(client, bob, url="https://example.com/bob")
    share(client, alice, link, team_id=team["id"])
    share(client, bob, bobs, team_id=team["id"])
    share(client, bob, bobs, email=CAROL)

    actor = alice if who == "owner removes" else bob
    response = client.delete(
        f"/api/teams/{team['id']}/members/{user_id(client, bob)}", headers=actor
    )

    assert response.status_code == 204
    assert get_status(client, bob, link) == 404
    assert get_status(client, alice, bobs) == 404
    # Bob keeps his link and his direct share; Alice's link stays in the team.
    assert get_status(client, bob, bobs) == 200
    assert {s["id"] for s in shared_links(client, carol)} == {link["id"], bobs["id"]}


def test_deleting_a_team_ends_its_shares_but_keeps_links(client, alice, bob, link):
    team = create_team(client, alice, members=[BOB])
    share(client, alice, link, team_id=team["id"])

    client.delete(f"/api/teams/{team['id']}", headers=alice)

    assert get_status(client, bob, link) == 404
    assert get_status(client, alice, link) == 200
    assert client.get(f"/api/links/{link['id']}/shares", headers=alice).json() == []


def test_deleting_a_link_removes_it_for_recipients(client, alice, bob, link):
    share(client, alice, link, email=BOB)

    assert client.delete(f"/api/links/{link['id']}", headers=alice).status_code == 204
    assert shared_links(client, bob) == []


# ---------- invalid shares ----------

def test_sharing_twice_returns_409(client, alice, link):
    team = create_team(client, alice)
    url = f"/api/links/{link['id']}/shares"
    for body in ({"email": BOB}, {"team_id": team["id"]}):
        share(client, alice, link, **body)
        assert_error(client.post(url, json={**body, "permission": "edit"}, headers=alice), 409)


def test_sharing_with_yourself_returns_400(client, alice, link):
    url = f"/api/links/{link['id']}/shares"
    assert_error(client.post(url, json={"email": "Alice@example.com"}, headers=alice), 400)


@pytest.mark.parametrize(
    "body",
    [
        {},
        {"email": BOB, "team_id": 1},
        {"email": "nope"},
        {"email": BOB, "permission": "admin"},
        {"email": BOB, "extra": 1},
    ],
)
def test_invalid_share_returns_422(client, alice, link, body):
    assert_error(client.post(f"/api/links/{link['id']}/shares", json=body, headers=alice), 422)


@pytest.mark.parametrize("both", [True, False])
def test_database_requires_exactly_one_target(client, db_session, alice, link, both):
    team = create_team(client, alice)
    targets = {"user_id": user_id(client, alice), "team_id": team["id"]} if both else {}
    db_session.add(LinkShare(link_id=link["id"], permission=SharePermission.VIEW, **targets))

    with pytest.raises(IntegrityError, match="ck_link_shares_one_target"):
        db_session.flush()
    db_session.rollback()
