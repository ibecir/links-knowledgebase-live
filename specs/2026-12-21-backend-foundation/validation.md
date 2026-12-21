# Phase 1 — Backend foundation & auth: Validation

Phase 1 is done and can be merged into `main` when **every** check below passes. Run commands from `backend/` with the venv active (`source .venv/bin/activate`) unless noted.

## 1. Setup from scratch works
```bash
/opt/homebrew/bin/python3.13 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # then set JWT_SECRET
alembic upgrade head
```
- [ ] Every line in `requirements.txt` is pinned with `==`.
- [ ] Install and migrate succeed with no errors.
- [ ] `alembic current` shows the head revision.
- [ ] `psql -h localhost linkknoledgebase -c '\d users'` shows:
  - `id`, `email` and `created_at`
  - a unique index on `email`
- [ ] `alembic downgrade base && alembic upgrade head` both succeed, proving the migration is reversible.

## 2. App runs
```bash
uvicorn app.main:app --reload
curl -s localhost:8000/api/health
```
- [ ] Returns `{"status":"ok"}`.
- [ ] `/docs` lists exactly `GET /api/health`, `POST /api/auth/login` and `GET /api/auth/me`.
- [ ] A CORS preflight from `http://localhost:5173` gets `access-control-allow-origin: http://localhost:5173`:
  ```bash
  curl -si -X OPTIONS localhost:8000/api/auth/me -H 'Origin: http://localhost:5173' -H 'Access-Control-Request-Method: GET'
  ```
- [ ] Starting without `JWT_SECRET` fails with a clear settings error.

## 3. Automated tests
```bash
pytest -q && pytest -q   # second run proves test isolation
```
Both runs pass, and `tests/test_auth.py` covers at least:
- [ ] Login with a new email returns `200`, the token type `bearer`, and the user.
- [ ] Logging in twice with the same email returns the same user `id`.
- [ ] `"  User@Example.COM "` and `user@example.com` resolve to the same user, stored lower-case.
- [ ] Login with an invalid email (`"not-an-email"`) or a missing body returns `422`.
- [ ] `/auth/me` with a valid token returns `200` and the correct user.
- [ ] `/auth/me` returns `401` with `WWW-Authenticate: Bearer` for each of these:
  - no header
  - a non-Bearer scheme
  - a garbage token
  - a token signed with a different secret
  - an expired token
  - a token for a user id that doesn't exist
- [ ] The decoded token has a string `sub` and an `exp` about 7 days (10080 min) after `iat`.

`tests/test_health.py`:
- [ ] `/api/health` returns `200 {"status":"ok"}`.

## 4. Manual end-to-end
```bash
TOKEN=$(curl -s -X POST localhost:8000/api/auth/login -H 'Content-Type: application/json' -d '{"email":"demo@example.com"}' | python3 -c 'import sys,json;print(json.load(sys.stdin)["access_token"])')
curl -s localhost:8000/api/auth/me -H "Authorization: Bearer $TOKEN"
curl -si localhost:8000/api/auth/me | head -1
```
- [ ] `/me` returns the demo user.
- [ ] A request without a token returns `HTTP/1.1 401`.
- [ ] Every response, including errors, is JSON.

## 5. Rules & scope
- [ ] Routers contain no SQL or business logic. That lives in `services/`.
- [ ] Every request and response body is a Pydantic model (`response_model` set).
- [ ] No `create_all` anywhere: `grep -rn create_all app tests` prints nothing.
- [ ] No secrets committed: `.env` is ignored, and `alembic.ini` contains no URL or credentials.
- [ ] No out-of-scope work: no `links` model or route, and no refresh, logout or password endpoints.
- [ ] `specs/tech-stack.md` updated:
  - Python 3.13 / PostgreSQL 16+
  - `JWT_EXPIRE_MINUTES=10080`
  - `TEST_DATABASE_URL`
  - `dependencies.py`

## 6. Git hygiene
- [ ] `specs/roadmap.md` marks Phase 1 as done.
- [ ] `git status` is clean on `feature/phase-1-backend-foundation`.
- [ ] `git diff --stat main...HEAD` touches only these:
  - `backend/`
  - `specs/2026-12-21-backend-foundation/`
  - `specs/roadmap.md`, `specs/tech-stack.md`
  - `README.md`
  - the carried-over Phase 0 spec renumbering

## 7. Sign-off
- [ ] Reviewer confirms checks 1–6 passed.
- [ ] Merged into `main`. The next phase is Phase 2, Links API (full CRUD).
