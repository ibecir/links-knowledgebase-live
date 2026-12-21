# Phase 1 — Backend foundation & auth: Plan

Work on branch `feature/phase-1-backend-foundation`. All paths are relative to `backend/` unless noted otherwise. See [`requirements.md`](requirements.md) for scope and decisions.

## 1. Environment & dependencies
1.1 Create the venv: `/opt/homebrew/bin/python3.13 -m venv .venv`.
1.2 Write `requirements.txt` with exact pins. Look up the current stable versions at implementation time; check them with Context7.
1.3 `pip install -r requirements.txt`.
1.4 Write `.env.example`, copy it to `.env`, and set a random `JWT_SECRET`.
1.5 `createdb linkknoledgebase` and `createdb linkknoledgebase_test`. The existing `linkmanager` DB belongs to another project and is not touched.

## 2. App bootstrap
2.1 `app/config.py`: `Settings` with these fields:
   - `database_url`, `test_database_url` (optional)
   - `jwt_secret` (required), `jwt_algorithm`, `jwt_expire_minutes`
   - `frontend_origin`

   Plus a cached `get_settings()`.
2.2 `app/routers/health.py`: `GET /health`.
2.3 `app/main.py`: create the app, add `CORSMiddleware` (origin from settings, credentials off, all methods and headers), include routers with `prefix="/api"`.
2.4 Smoke check: `uvicorn app.main:app --reload`, then `curl localhost:8000/api/health`.

## 3. Database wiring & Alembic
3.1 `app/database.py`: `engine`, `SessionLocal`, `class Base(DeclarativeBase)`, `get_db()`.
3.2 Delete `alembic/.gitkeep`, then run `alembic init alembic` from `backend/`.
3.3 Edit `alembic.ini`: clear `sqlalchemy.url`.
3.4 Edit `alembic/env.py`:
   - Import `app.models` and set `target_metadata = Base.metadata`.
   - Use the URL from `get_settings().database_url` unless `config` already has one set.
3.5 Check: `alembic upgrade head` runs cleanly against the empty database.

## 4. User model & migration
4.1 `app/models/user.py`: `User` with `id`, `email` (unique, indexed), and `created_at` (server default `now()`).
4.2 `app/models/__init__.py`: `from .user import User`.
4.3 `alembic revision --autogenerate -m "create users table"`. Review the generated file and keep only `users`.
4.4 `alembic upgrade head`, then `\d users` in `psql` to confirm.

## 5. JWT auth
5.1 `app/schemas/auth.py`: `LoginRequest`, `UserOut` (`from_attributes=True`), `TokenResponse`.
5.2 `app/services/auth_service.py`: `normalize_email`, `get_or_create_user`, `create_access_token`, `decode_access_token`.
5.3 `app/dependencies.py`: `get_current_user` returns `401` with `WWW-Authenticate: Bearer` in all of these cases:
   - missing header
   - wrong scheme
   - bad signature
   - expired token
   - non-numeric `sub`
   - unknown user
5.4 `app/routers/auth.py`: `POST /auth/login`, `GET /auth/me`. Register it in `main.py`.
5.5 Manual check in `/docs`: login, then authorize, then `/me`.

## 6. Tests
6.1 `tests/conftest.py`:
   - Set the env so settings use `TEST_DATABASE_URL`.
   - Session fixture: run `alembic upgrade head` on the test DB.
   - Per-test fixture: open a connection, begin a transaction, and bind a session using savepoints.
   - Override `get_db`, yield a `TestClient`, then roll back.
6.2 `tests/test_health.py`.
6.3 `tests/test_auth.py`: every case listed in [`validation.md`](validation.md) §3.
6.4 `pytest -q` passes. Run it twice, to prove isolation.

## 7. Docs & constitution
7.1 Update `specs/tech-stack.md`:
   - Python 3.13 / PostgreSQL 16+
   - `JWT_EXPIRE_MINUTES=10080`
   - `TEST_DATABASE_URL` and `createdb linkknoledgebase_test`
   - `app/dependencies.py` in the structure
7.2 Add a short "Backend (dev)" note to `README.md` with the setup commands. The full README still comes in Phase 6.

## 8. Validate, update roadmap, commit
8.1 Run every check in [`validation.md`](validation.md).
8.2 Mark Phase 1 done in `specs/roadmap.md` (`### Phase 1 — Backend foundation & auth ✅`).
8.3 Commit on the branch. Use two commits:
   - `Roadmap: merge phases into 0–9`: the carried-over renumbering
   - `Phase 1: backend foundation & email JWT auth`
