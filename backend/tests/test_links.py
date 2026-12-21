from datetime import datetime

import pytest


def auth_header(client, email):
    token = client.post("/api/auth/login", json={"email": email}).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def alice(client):
    return auth_header(client, "alice@example.com")


@pytest.fixture
def bob(client):
    return auth_header(client, "bob@example.com")


def create(client, headers, **fields):
    response = client.post("/api/links", json=fields, headers=headers)
    assert response.status_code == 201, response.text
    return response.json()


def assert_error(response, status_code):
    assert response.status_code == status_code
    assert "detail" in response.json()


# ---------- auth ----------

@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("GET", "/api/links"),
        ("POST", "/api/links"),
        ("GET", "/api/links/1"),
        ("PUT", "/api/links/1"),
        ("PATCH", "/api/links/1"),
        ("DELETE", "/api/links/1"),
    ],
)
def test_every_endpoint_requires_a_token(client, method, path):
    response = client.request(method, path, json={"url": "https://example.com"})

    assert_error(response, 401)
    assert response.headers["www-authenticate"] == "Bearer"


# ---------- create ----------

def test_create_returns_pending_link(client, alice):
    response = client.post(
        "/api/links",
        json={"url": "https://fastapi.tiangolo.com/", "title": "FastAPI", "description": "Docs"},
        headers=alice,
    )

    assert response.status_code == 201
    body = response.json()
    assert isinstance(body["id"], int)
    assert body["url"] == "https://fastapi.tiangolo.com/"
    assert body["title"] == "FastAPI"
    assert body["description"] == "Docs"
    assert body["status"] == "pending"
    assert body["created_at"]
    assert body["updated_at"]
    assert set(body) == {"id", "url", "title", "description", "status", "created_at", "updated_at"}


def test_create_with_only_url(client, alice):
    body = create(client, alice, url="https://example.com/a")

    assert body["title"] is None
    assert body["description"] is None


def test_create_trims_text_and_turns_blank_into_null(client, alice):
    body = create(client, alice, url="https://example.com/a", title="  Hello  ", description="   ")

    assert body["title"] == "Hello"
    assert body["description"] is None


def test_create_normalizes_url(client, alice):
    body = create(client, alice, url="  HTTPS://Example.COM  ")

    assert body["url"] == "https://example.com/"


def test_create_duplicate_url_returns_409(client, alice):
    create(client, alice, url="https://example.com/a")

    assert_error(client.post("/api/links", json={"url": "https://example.com/a"}, headers=alice), 409)


def test_create_same_url_written_differently_returns_409(client, alice):
    create(client, alice, url="https://Example.com")

    response = client.post("/api/links", json={"url": "https://example.com/"}, headers=alice)

    assert_error(response, 409)


def test_two_users_can_save_the_same_url(client, alice, bob):
    create(client, alice, url="https://example.com/shared")
    create(client, bob, url="https://example.com/shared")


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"url": ""},
        {"url": "not a url"},
        {"url": "example.com"},
        {"url": "ftp://example.com/file"},
        {"url": "javascript:alert(1)"},
        {"url": "https://example.com", "title": "x" * 256},
        {"url": "https://example.com", "description": "x" * 2001},
        {"url": "https://example.com", "status": "ingested"},
        {"url": "https://example.com", "user_id": 1},
    ],
)
def test_create_rejects_invalid_input(client, alice, payload):
    assert_error(client.post("/api/links", json=payload, headers=alice), 422)


def test_create_accepts_maximum_lengths(client, alice):
    body = create(client, alice, url="https://example.com", title="x" * 255, description="y" * 2000)

    assert len(body["title"]) == 255
    assert len(body["description"]) == 2000


# ---------- list ----------

def test_list_is_empty_for_new_user(client, alice):
    response = client.get("/api/links", headers=alice)

    assert response.status_code == 200
    assert response.json() == []


def test_list_returns_newest_first(client, alice):
    first = create(client, alice, url="https://example.com/1")
    second = create(client, alice, url="https://example.com/2")
    third = create(client, alice, url="https://example.com/3")

    ids = [link["id"] for link in client.get("/api/links", headers=alice).json()]

    assert ids == [third["id"], second["id"], first["id"]]


def test_list_only_contains_own_links(client, alice, bob):
    mine = create(client, alice, url="https://example.com/alice")
    create(client, bob, url="https://example.com/bob")

    alice_links = client.get("/api/links", headers=alice).json()

    assert [link["id"] for link in alice_links] == [mine["id"]]


# ---------- get ----------

def test_get_returns_link(client, alice):
    link = create(client, alice, url="https://example.com/a", title="A")

    response = client.get(f"/api/links/{link['id']}", headers=alice)

    assert response.status_code == 200
    assert response.json() == link


def test_non_integer_id_returns_422(client, alice):
    assert_error(client.get("/api/links/abc", headers=alice), 422)


# ---------- put ----------

def test_put_replaces_all_fields(client, alice):
    link = create(client, alice, url="https://example.com/old", title="Old", description="Old notes")

    response = client.put(
        f"/api/links/{link['id']}",
        json={"url": "https://example.com/new", "title": "New"},
        headers=alice,
    )

    assert response.status_code == 200
    body = response.json()
    assert body["url"] == "https://example.com/new"
    assert body["title"] == "New"
    assert body["description"] is None  # omitted -> cleared


def test_put_without_url_returns_422(client, alice):
    link = create(client, alice, url="https://example.com/a")

    assert_error(client.put(f"/api/links/{link['id']}", json={"title": "T"}, headers=alice), 422)


def test_put_to_existing_url_returns_409(client, alice):
    create(client, alice, url="https://example.com/taken")
    link = create(client, alice, url="https://example.com/a")

    response = client.put(
        f"/api/links/{link['id']}", json={"url": "https://example.com/taken"}, headers=alice
    )

    assert_error(response, 409)
    unchanged = client.get(f"/api/links/{link['id']}", headers=alice).json()
    assert unchanged["url"] == "https://example.com/a"


def test_put_with_its_own_url_is_not_a_duplicate(client, alice):
    link = create(client, alice, url="https://example.com/a", title="Old")

    response = client.put(
        f"/api/links/{link['id']}", json={"url": "https://example.com/a", "title": "New"}, headers=alice
    )

    assert response.status_code == 200
    assert response.json()["title"] == "New"


# ---------- patch ----------

def test_patch_changes_only_sent_fields(client, alice):
    link = create(client, alice, url="https://example.com/a", title="Title", description="Notes")

    response = client.patch(f"/api/links/{link['id']}", json={"title": "Renamed"}, headers=alice)

    assert response.status_code == 200
    body = response.json()
    assert body["title"] == "Renamed"
    assert body["url"] == "https://example.com/a"
    assert body["description"] == "Notes"


def test_patch_null_clears_title(client, alice):
    link = create(client, alice, url="https://example.com/a", title="Title")

    response = client.patch(f"/api/links/{link['id']}", json={"title": None}, headers=alice)

    assert response.status_code == 200
    assert response.json()["title"] is None


def test_patch_url(client, alice):
    link = create(client, alice, url="https://example.com/a")

    response = client.patch(
        f"/api/links/{link['id']}", json={"url": "https://example.com/b"}, headers=alice
    )

    assert response.status_code == 200
    assert response.json()["url"] == "https://example.com/b"


def test_patch_null_url_returns_422(client, alice):
    link = create(client, alice, url="https://example.com/a")

    assert_error(client.patch(f"/api/links/{link['id']}", json={"url": None}, headers=alice), 422)


@pytest.mark.parametrize(
    "payload", [{"url": "not a url"}, {"title": "x" * 256}, {"status": "ingested"}]
)
def test_patch_rejects_invalid_input(client, alice, payload):
    link = create(client, alice, url="https://example.com/a")

    assert_error(client.patch(f"/api/links/{link['id']}", json=payload, headers=alice), 422)


def test_patch_to_existing_url_returns_409(client, alice):
    create(client, alice, url="https://example.com/taken")
    link = create(client, alice, url="https://example.com/a")

    response = client.patch(
        f"/api/links/{link['id']}", json={"url": "https://example.com/taken"}, headers=alice
    )

    assert_error(response, 409)


def test_update_refreshes_updated_at_only(client, alice):
    link = create(client, alice, url="https://example.com/a")

    body = client.patch(f"/api/links/{link['id']}", json={"title": "New"}, headers=alice).json()

    assert datetime.fromisoformat(body["updated_at"]) > datetime.fromisoformat(link["updated_at"])
    assert body["created_at"] == link["created_at"]
    assert body["status"] == "pending"


# ---------- delete ----------

def test_delete_removes_link(client, alice):
    link = create(client, alice, url="https://example.com/a")

    response = client.delete(f"/api/links/{link['id']}", headers=alice)

    assert response.status_code == 204
    assert response.content == b""
    assert_error(client.get(f"/api/links/{link['id']}", headers=alice), 404)
    assert client.get("/api/links", headers=alice).json() == []


def test_deleted_url_can_be_saved_again(client, alice):
    link = create(client, alice, url="https://example.com/a")
    client.delete(f"/api/links/{link['id']}", headers=alice)

    create(client, alice, url="https://example.com/a")


# ---------- not found & ownership ----------

ITEM_REQUESTS = [
    ("GET", None),
    ("PUT", {"url": "https://example.com/hijack"}),
    ("PATCH", {"title": "hijacked"}),
    ("DELETE", None),
]


@pytest.mark.parametrize(("method", "payload"), ITEM_REQUESTS)
def test_missing_link_returns_404(client, alice, method, payload):
    response = client.request(method, "/api/links/999999999", json=payload, headers=alice)

    assert_error(response, 404)


@pytest.mark.parametrize(("method", "payload"), ITEM_REQUESTS)
def test_other_users_link_returns_404_and_is_untouched(client, alice, bob, method, payload):
    link = create(client, bob, url="https://example.com/bob", title="Bob's")

    response = client.request(method, f"/api/links/{link['id']}", json=payload, headers=alice)

    assert_error(response, 404)
    assert client.get(f"/api/links/{link['id']}", headers=bob).json() == link
