# Phase 2 — Links API (full CRUD): Validation

Phase 2 is done and can be merged into `main` when **every** check below passes. Run commands from `backend/` with the venv active (`source .venv/bin/activate`) unless noted.

## 1. Migration
```bash
alembic upgrade head
psql -h localhost linkknoledgebase -c '\d links' -c '\dT+ link_status'
alembic downgrade -1 && alembic upgrade head
```
- [ ] `alembic current` shows the new head revision.
- [ ] `\d links` shows:
  - `id`, `user_id`, `url`, `title`, `description`, `status`, `created_at`, `updated_at`
  - `status` of type `link_status`, not null, default `'pending'`
  - a foreign key on `user_id` → `users(id)` with `ON DELETE CASCADE`
  - the unique constraint `uq_links_user_id_url` on `(user_id, url)`
- [ ] `link_status` has exactly `pending`, `processing`, `ingested`, `failed`.
- [ ] The downgrade removes both the `links` table and the `link_status` type; the upgrade recreates them.

## 2. App runs
```bash
uvicorn app.main:app --reload
```
- [ ] `/docs` lists the Phase 1 endpoints plus `GET/POST /api/links` and `GET/PUT/PATCH/DELETE /api/links/{link_id}`.

## 3. Automated tests
```bash
pytest -q && pytest -q   # second run proves test isolation
```
Both runs pass, and `tests/test_links.py` covers at least:

**Auth**
- [ ] Every `/api/links` endpoint returns `401` without a token.

**Create & list**
- [ ] `POST` returns `201` with `id`, the url, title, description, `status: "pending"`, `created_at` and `updated_at`.
- [ ] `POST` with only a `url` stores `title` and `description` as `null`.
- [ ] `title`/`description` are trimmed, and whitespace-only values become `null`.
- [ ] The URL is normalized (`HTTPS://Example.COM` → `https://example.com/`).
- [ ] `GET /api/links` returns the user's links, newest first.
- [ ] `GET /api/links` returns `[]` for a user with no links.
- [ ] User A's list never contains user B's links.

**Read, update, delete**
- [ ] `GET /api/links/{id}` returns the link.
- [ ] `PUT` replaces url, title and description; an omitted title/description becomes `null`.
- [ ] `PATCH` changes only the fields sent, and `"title": null` clears the title.
- [ ] An update refreshes `updated_at` and leaves `created_at` and `status` unchanged.
- [ ] `DELETE` returns `204` with an empty body, and a following `GET` returns `404`.

**Errors**
- [ ] `404` for a link id that doesn't exist, on GET, PUT, PATCH and DELETE.
- [ ] `404` for another user's link, on GET, PUT, PATCH and DELETE, and that link is left unchanged.
- [ ] `409` when creating a URL the user already saved, including the same URL written differently (`https://Example.com` vs `https://example.com/`).
- [ ] `409` when PUT or PATCH changes a link's URL to one of the user's other URLs.
- [ ] Two different users can save the same URL (`201` both times).
- [ ] `422` on create for:
  - a missing url
  - a non-http(s) URL (`ftp://…`, `javascript:…`)
  - a string that is not a URL
  - a title over 255 characters, a description over 2000
  - an unknown field such as `status`
- [ ] `422` on PATCH with `"url": null` and on PUT without a url.
- [ ] `422` for a non-integer id (`/api/links/abc`).
- [ ] Every error response is JSON with a `detail` key.

## 4. Manual end-to-end
```bash
TOKEN=$(curl -s -X POST localhost:8000/api/auth/login -H 'Content-Type: application/json' -d '{"email":"demo@example.com"}' | python3 -c 'import sys,json;print(json.load(sys.stdin)["access_token"])')
H="Authorization: Bearer $TOKEN"
curl -s -X POST localhost:8000/api/links -H "$H" -H 'Content-Type: application/json' -d '{"url":"https://fastapi.tiangolo.com","title":"FastAPI"}'
curl -s localhost:8000/api/links -H "$H"
curl -si -X POST localhost:8000/api/links -H "$H" -H 'Content-Type: application/json' -d '{"url":"https://fastapi.tiangolo.com/"}' | head -1
```
- [ ] Create returns `201` with `status: "pending"`.
- [ ] The list shows the new link.
- [ ] The duplicate returns `HTTP/1.1 409`.
- [ ] PATCH and DELETE work from `/docs`.

## 5. Rules & scope
- [ ] Routers contain no SQL or business logic. That lives in `services/`.
- [ ] `link_service` does not import FastAPI.
- [ ] Every request and response body is a Pydantic model (`response_model` set).
- [ ] No `create_all` anywhere: `grep -rn create_all app tests` prints nothing.
- [ ] No out-of-scope work: no frontend, no status-changing endpoint, no RAG code, no pagination.

## 6. Git hygiene
- [ ] `specs/roadmap.md` marks Phase 2 as done.
- [ ] `git status` is clean on `feature/phase-2-links-api`.
- [ ] `git diff --stat main...HEAD` touches only `backend/`, `specs/2026-12-21-links-api/`, `specs/roadmap.md` and `specs/tech-stack.md`.

## 7. Sign-off
- [ ] Reviewer confirms checks 1–6 passed.
- [ ] Merged into `main`. The next phase is Phase 3, Frontend foundation, login & links list.
