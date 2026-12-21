# Roadmap — Link Manager

Work is delivered in **very small phases**. Each phase ends in a runnable, verifiable state; do not start the next phase until the current one's "Done when" holds. See `mission.md` for the why and `tech-stack.md` for the how.

## MVP

### Phase 0 — Repo skeleton ✅
- Create `backend/` and `frontend/` folders, root `.gitignore`, root `README.md` stub.
- **Done when:** folder structure matches `tech-stack.md`.

### Phase 1 — Backend bootstrap
- `requirements.txt`, `config.py` (pydantic-settings), `main.py` with CORS and `GET /api/health`.
- First pytest smoke test for `/api/health`.
- **Done when:** `uvicorn app.main:app --reload` serves `{"status": "ok"}` and `pytest` passes.

### Phase 2 — Database wiring
- `database.py` (engine, `SessionLocal`, `Base`, `get_db`), Alembic init pointed at `DATABASE_URL` and `Base.metadata`.
- **Done when:** `alembic upgrade head` runs against local Postgres without errors.

### Phase 3 — User model
- `models/user.py` (`id`, `email` unique, `created_at`) + migration.
- **Done when:** `users` table exists after `alembic upgrade head`.

### Phase 4 — JWT auth (email only)
- `schemas/auth.py`, `services/auth_service.py` (get-or-create user, create/decode JWT), `routers/auth.py` (`POST /api/auth/login`, `GET /api/auth/me`), `get_current_user` dependency.
- Tests: login creates user, login twice returns same user, `/me` with valid token, `401` without/with bad token, `422` on invalid email.
- **Done when:** tests pass.

### Phase 5 — Link model
- `models/link.py` with status enum (`pending|processing|ingested|failed`, default `pending`), FK to user, unique `(user_id, url)` + migration.
- **Done when:** `links` table exists with correct constraints.

### Phase 6 — Create & list links
- `schemas/link.py`, `services/link_service.py`, `routers/links.py`: `POST /api/links` (201, status `pending`), `GET /api/links` (current user only, newest first).
- Tests: create, list, default status is `pending`, `409` on duplicate URL, `422` on invalid URL, user A cannot see user B's links.
- **Done when:** tests pass.

### Phase 7 — Get, update, delete links
- `GET/PUT/PATCH/DELETE /api/links/{id}`.
- Tests: happy paths, `404` for missing and for another user's link, `204` on delete, `409` on update to a duplicate URL.
- **Done when:** tests pass; full CRUD works in `/docs`.

### Phase 8 — Frontend bootstrap
- Vite React app, React Router, global CSS with palette variables, `Layout` shell (header + container).
- **Done when:** `npm run dev` shows the warm-themed shell, responsive on mobile width.

### Phase 9 — API service, auth store, login
- `services/api.js` (fetch wrapper + auth/link functions), `context/authStore.js` (Zustand, persisted), `LoginPage` (email input, loading/error), protected route redirecting to login.
- **Done when:** entering an email logs in, reload keeps the session, logout clears it.

### Phase 10 — Links list
- `hooks/useLinks`, `LinksPage`, `LinkCard`, `StatusBadge`; loading, empty and error states.
- **Done when:** the user's links render with status badges; other users' links never appear.

### Phase 11 — Add & edit link
- `LinkForm` (url required, title, description) for create and edit; inline validation and server error display (e.g. duplicate URL).
- **Done when:** links can be created and edited from the UI.

### Phase 12 — Delete & mobile polish
- Delete with confirmation, button loading states; review layout at phone/tablet/desktop widths.
- **Done when:** full CRUD works from the UI on a phone-sized screen.

### Phase 13 — Integration & docs
- End-to-end manual check (two different emails, full CRUD each), finalize root `README.md` run instructions, confirm both `.env.example` files.
- **Done when:** a fresh clone can be run by following the README only.

## Future (high level)

### Phase 14 — RAG ingestion
- On link creation, call the RAG service API (background task). Status moves `pending → processing → ingested | failed`; add a "retry" action for `failed` links. Config via `RAG_API_URL` / `RAG_API_KEY`.

### Phase 15 — Ask your links
- Question endpoint that queries the user's knowledge base through the RAG API, plus a simple chat/question page showing the answer and source links.

### Phase 16 — MCP tool
- MCP server exposing tools such as `add_link`, `list_links` and `ask_knowledge_base`, authenticated per user (JWT), reusing the existing services.
