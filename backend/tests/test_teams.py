import pytest
from sqlalchemy import select

from app.models import User
from tests.helpers import assert_error, auth_header, create_team, user_id

BOB = "bob@example.com"


def teams(client, headers):
    return client.get("/api/teams", headers=headers).json()


def emails(team):
    return [m["email"] for m in team["members"]]


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("GET", "/api/teams"),
        ("POST", "/api/teams"),
        ("PATCH", "/api/teams/1"),
        ("DELETE", "/api/teams/1"),
        ("POST", "/api/teams/1/members"),
        ("DELETE", "/api/teams/1/members/1"),
    ],
)
def test_every_endpoint_requires_a_token(client, method, path):
    assert_error(client.request(method, path), 401)


def test_creator_is_owner_and_member(client, alice):
    team = create_team(client, alice, "  Research  ")

    assert set(team) == {"id", "name", "owner_id", "members", "created_at"}
    assert team["name"] == "Research"
    assert team["owner_id"] == user_id(client, alice)
    assert emails(team) == ["alice@example.com"]
    assert teams(client, alice) == [team]


@pytest.mark.parametrize("body", [{}, {"name": "  "}, {"name": "x" * 101}, {"name": "a", "x": 1}])
def test_create_rejects_invalid_input(client, alice, body):
    assert_error(client.post("/api/teams", json=body, headers=alice), 422)


def test_team_names_are_unique_per_owner(client, alice, bob):
    create_team(client, alice, "One")
    two = create_team(client, alice, "Two")
    create_team(client, bob, "One")

    assert_error(client.post("/api/teams", json={"name": "One"}, headers=alice), 409)
    assert_error(client.patch(f"/api/teams/{two['id']}", json={"name": "One"}, headers=alice), 409)
    assert [t["name"] for t in teams(client, alice)] == ["One", "Two"]


def test_owner_manages_team(client, alice, bob):
    team = create_team(client, alice, "Old", members=[" BOB@example.com "])
    url = f"/api/teams/{team['id']}"
    assert emails(team) == ["alice@example.com", BOB]

    renamed = client.patch(url, json={"name": "New"}, headers=alice)
    assert renamed.status_code == 200
    assert renamed.json() == {**team, "name": "New"}
    assert teams(client, bob) == [renamed.json()]

    removed = client.delete(f"{url}/members/{user_id(client, bob)}", headers=alice)
    assert removed.status_code == 204
    assert teams(client, bob) == []
    assert emails(teams(client, alice)[0]) == ["alice@example.com"]

    assert client.delete(url, headers=alice).status_code == 204
    assert teams(client, alice) == []


@pytest.mark.parametrize(("in_team", "expected"), [(True, 403), (False, 404)])
def test_others_cannot_manage_team(client, db_session, alice, bob, in_team, expected):
    team = create_team(client, alice, members=[BOB] if in_team else [])
    url = f"/api/teams/{team['id']}"

    assert_error(client.patch(url, json={"name": "Mine"}, headers=bob), expected)
    assert_error(client.delete(url, headers=bob), expected)
    new = {"email": "new@example.com"}
    assert_error(client.post(f"{url}/members", json=new, headers=bob), expected)
    assert_error(client.delete(f"{url}/members/{team['owner_id']}", headers=bob), expected)

    assert teams(client, alice) == [team]
    # A refused request does not create the user.
    assert db_session.scalar(select(User).where(User.email == "new@example.com")) is None


def test_adding_a_member_twice_returns_409(client, alice):
    team = create_team(client, alice, members=[BOB])
    url = f"/api/teams/{team['id']}/members"

    assert_error(client.post(url, json={"email": BOB}, headers=alice), 409)
    assert_error(client.post(url, json={"email": "alice@example.com"}, headers=alice), 409)
    assert_error(client.post(url, json={"email": "nope"}, headers=alice), 422)


def test_unknown_email_sees_team_on_first_login(client, alice):
    team = create_team(client, alice, members=["new@example.com"])

    assert teams(client, auth_header(client, "new@example.com")) == [team]


def test_removing_a_non_member_returns_404(client, alice, bob):
    team = create_team(client, alice)

    url = f"/api/teams/{team['id']}/members/{user_id(client, bob)}"
    assert_error(client.delete(url, headers=alice), 404)


def test_member_can_leave_but_owner_cannot(client, alice, bob):
    team = create_team(client, alice, members=[BOB])
    url = f"/api/teams/{team['id']}/members"

    assert client.delete(f"{url}/{user_id(client, bob)}", headers=bob).status_code == 204
    assert teams(client, bob) == []
    assert_error(client.delete(f"{url}/{team['owner_id']}", headers=alice), 400)
    assert len(teams(client, alice)) == 1
