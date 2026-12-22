def auth_header(client, email):
    token = client.post("/api/auth/login", json={"email": email}).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def user_id(client, headers):
    return client.get("/api/auth/me", headers=headers).json()["id"]


def create(client, headers, **fields):
    """Create a link."""
    response = client.post("/api/links", json=fields, headers=headers)
    assert response.status_code == 201, response.text
    return response.json()


def create_team(client, headers, name="Team", members=()):
    response = client.post("/api/teams", json={"name": name}, headers=headers)
    assert response.status_code == 201, response.text
    team = response.json()
    for email in members:
        response = client.post(
            f"/api/teams/{team['id']}/members", json={"email": email}, headers=headers
        )
        assert response.status_code == 201, response.text
        team = response.json()
    return team


def share(client, headers, link, **body):
    response = client.post(f"/api/links/{link['id']}/shares", json=body, headers=headers)
    assert response.status_code == 201, response.text
    return response.json()


def shared_links(client, headers):
    response = client.get("/api/links/shared", headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


def assert_error(response, status_code):
    assert response.status_code == status_code
    assert "detail" in response.json()
