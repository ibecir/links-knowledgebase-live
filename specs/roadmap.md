# Roadmap — Link Manager

Work is delivered in **small phases**. Each phase ends in a runnable, verifiable state; do not start the next phase until the current one's "Done when" holds. See `mission.md` for the why and `tech-stack.md` for the how.

## MVP

### Phase 0 — Repo skeleton ✅
- Create `backend/` and `frontend/` folders, root `.gitignore`, root `README.md` stub.
- **Done when:** folder structure matches `tech-stack.md`.

### Phase 1 — Backend foundation & auth ✅
- **Bootstrap:** `requirements.txt`, `.env.example`, `config.py` (pydantic-settings), `main.py` with CORS and `GET /api/health`.
- **Database wiring:** `database.py` (engine, `SessionLocal`, `Base`, `get_db`), Alembic init pointed at `DATABASE_URL` and `Base.metadata` (delete `backend/alembic/.gitkeep` before `alembic init`).
- **User model:** `models/user.py` (`id`, `email` unique, `created_at`) + migration.
- **JWT auth (email only):** `schemas/auth.py`, `services/auth_service.py` (get-or-create user, create/decode JWT), `routers/auth.py` (`POST /api/auth/login`, `GET /api/auth/me`), `get_current_user` dependency.
- Tests: `/api/health` smoke test; login creates user, login twice returns same user, `/me` with valid token, `401` without/with bad token, `422` on invalid email.
- **Done when:** `alembic upgrade head` creates the `users` table on local Postgres, `uvicorn app.main:app --reload` serves `{"status": "ok"}` at `/api/health`, and `pytest` passes.

### Phase 2 — Links API (full CRUD) ✅
- **Link model:** `models/link.py` with status enum (`pending|processing|ingested|failed`, default `pending`), FK to user, unique `(user_id, url)` + migration.
- **Endpoints:** `schemas/link.py`, `services/link_service.py`, `routers/links.py`:
  - `POST /api/links` (201, status `pending`) and `GET /api/links` (current user only, newest first).
  - `GET/PUT/PATCH/DELETE /api/links/{id}`.
- Tests:
  - Create and list; default status is `pending`; user A cannot see user B's links.
  - Get, update and delete; `204` on delete.
  - Errors: `404` for a missing link or another user's link; `409` on a duplicate URL (create or update); `422` on an invalid URL.
- **Done when:** the `links` table exists with correct constraints, `pytest` passes, and full CRUD works in `/docs`.

### Phase 3 — Frontend foundation, login & links list ✅
- **Bootstrap:** Vite React app, `.env.example`, React Router, global CSS with palette variables, `Layout` shell (header + container).
- **Auth:** `services/api.js` (fetch wrapper + auth/link functions), `context/authStore.js` (Zustand, persisted), `LoginPage` (email input, loading/error), protected route redirecting to login, logout.
- **Links list:** `hooks/useLinks`, `LinksPage`, `LinkCard`, `StatusBadge`; loading, empty and error states.
- **Done when:**
  - `npm run dev` shows the warm-themed app, responsive on mobile width.
  - Entering an email logs in, reloading keeps the session, and logout clears it.
  - The user's links render with status badges, and other users' links never appear.

### Phases 4–6 — Link management UI, mobile polish & docs ✅
Delivered together as one phase (`specs/2026-12-21-link-management/`).
- **Add & edit (4):** `LinkForm` (url required, title, description) for create and edit; inline validation and server error display (e.g. duplicate URL).
- **Delete & mobile polish (5):** delete with confirmation, button loading states; review layout at phone/tablet/desktop widths.
- **Integration & docs (6):** end-to-end manual check (two different emails, full CRUD each), finalize root `README.md` run instructions, confirm both `.env.example` files.
- **Done when:** links can be created, edited and deleted from the UI on a phone-sized screen, and a fresh clone can be run by following the README only.

## After the MVP

### Phase 7 — Teams & link sharing ✅
Spec: `specs/2026-12-22-sharing-teams/`.
- **Data:** `teams`, `team_members` and `link_shares` tables + migration.
- **Teams API:** create, list, rename and delete teams; add and remove members; leave a team.
- **Sharing API:** share a link with a user (by email) or a team as `view` or `edit`; list, change and remove shares; list the links shared with me. Recipients can read a link, and update it with `edit`.
- **Frontend:** Teams page, "My links" / "Shared with me" tabs, and sharing from the user's own link cards. Forms and confirmations open in modals.
- Tests: team roles, view vs. edit, access ending when a share, membership or team is removed, and unknown emails.
- **Done when:** a user can create a team, share one link with several users and teams from the UI, recipients see it under "Shared with me" with the right permission, nobody else can reach it, and `pytest` passes.

### Phase 8 — Link health with n8n ✅
Spec: `specs/2026-12-22-n8n-link-health/`. Five workflows on the local n8n instance, stored in the repo under `n8n/`.
- **App:** a link's `health` (`unchecked|ok|broken|unsure`), separate from the RAG `status`, + migration; a "Broken" badge on link cards.
- **Check links:** shared sub-workflow that decides whether a URL works.
- **Google Sheet report:** check the links in a given sheet and write the result next to each one.
- **Scan database links:** check every saved link and store its health.
- **Daily broken links email:** once a day, scan, then email each user their own broken links.
- **Fill in missing titles:** read the page title for links saved without one.
- **Done when:** all five workflows run on the local n8n instance, a broken link shows as broken in the sheet, the database and the app, and its owner gets one email a day listing it.

### Phase 9 — Share notifications with n8n ✅
Spec: `specs/2026-12-22-share-notifications/`. Starts after Phase 8 is merged; uses the same Gmail credential.
- **Backend:** after a link is shared, call an n8n webhook with the link, who shared it and who receives it. Sharing never waits for it or fails because of it.
- **Workflow:** `LM · Share notification` emails each recipient the shared link: the person, or every team member except the one sharing.
- Tests: the right recipients, no call for refused or changed shares, and sharing still works when n8n is off.
- **Done when:** sharing a link with a person or a team from the UI emails each recipient that link, sharing works the same with n8n stopped, and `pytest` passes.

## Development tools

### Phase 10 — UI checks with Playwright MCP ✅
Spec: `specs/2026-12-23-playwright-mcp/`. A development tool; the app itself does not change.
- **Server:** Playwright MCP in the project's `.mcp.json`, so Claude can use the app in a real browser.
- **`/ui-check` skill:** runs a second copy of the app on its own database, then checks that existing features still work and that every screen fits phones, tablets and desktops.
- **Workflow:** the check runs after every new feature, and a phase is not done until it passes.
- **First check** of the app as it is now.
- **Done when:** `/ui-check` passes on the current app, and leaves your data and running apps untouched.

### Phase 11 — Library docs with Context7 MCP
Spec: `specs/2026-12-23-context7-mcp/`. A development tool, plus the fixes from its first check.
- **Server:** Context7 MCP in `.mcp.json`, so code is written against the current docs of the libraries we use. The API key stays out of the repo.
- **`/docs-check` skill:** checks new code against those docs, fixes small findings and reports the rest.
- **Workflow:** runs after a feature is implemented and before `/ui-check`.
- **First check** of the whole codebase: four defects and a few small updates.
- **Done when:** the defects are fixed with tests, and `/docs-check` and then `/ui-check` pass.

### Phase 12 — Google Sheet report from Claude Code
Spec: `specs/2026-12-23-n8n-mcp/`. A development tool; the app itself does not change.
- **Server:** the local n8n's own MCP server in `.mcp.json`. The access token stays out of the repo.
- **`/sheet-report` command:** runs `LM · Google Sheet report` on a sheet and reports the result.
- **Workflow:** ends by itself when started through MCP, instead of waiting for someone to open its last form page.
- **Done when:** `/sheet-report <sheet url>` updates the sheet and reports the counts, a wrong sheet gives a clear message, no run is left waiting, and the form still works in the browser.

## AI assistants

### Phase 13 — Links MCP server
Spec: `specs/2026-12-23-links-mcp/`. Runs locally for now, and is built so that deploying it later is configuration only.
- **Server:** our own MCP server at `/mcp`, inside the backend, using the same services and access rules as the API.
- **Tools:** `create_link`, `read_links`, `update_link` and `delete_link`.
- **Auth:** the JWT from the email login, as a bearer token. No OAuth.
- Tests: every tool, the access rules, refused tokens and refused hosts.
- **Done when:** Claude Code can create, read, update and delete a user's links through the MCP server, a request without a valid token gets `401`, and `pytest` passes.

## Knowledge base

### Phases 14–15 — Questions ✅
Spec: `specs/2026-12-24-questions/`. Delivered together as one phase. The RAG runs inside the backend with local Ollama models, instead of the external RAG API planned before.
- **Data:** `link_embeddings` table (pgvector) + migration.
- **Ingestion:** read a link's page, strip the HTML, split it into chunks of 1000 characters with 100 overlap, and store their embeddings. Starts when a link is saved in the app, and from a button on the user's own link cards.
- **Questions tab:** a question is answered from the user's own links by hybrid search (70% meaning, 30% keywords) and a local chat model, with the links it used.
- Tests: ingestion, ranking, Ollama being off, and that nobody gets answers from another user's links.
- **Done when:** a user can save a link, ask about its content in the Questions tab and get an answer with its sources, another user cannot, and `pytest` passes.

## Deployment

### Phase 16 — Deployment
Spec: `specs/2026-12-25-deployment/`. Replaces the earlier plan for this phase, which is now Phase 17.
- **Models:** OpenRouter free models instead of Ollama, locally and in production.
- **Database:** DigitalOcean Managed PostgreSQL, and a script that copies the local database to it.
- **Backend and frontend:** Render's free plan, created with Terraform.
- **Redeploys:** GitHub Actions after every merge to `main`. Render does not deploy by itself.
- **Done when:** the live app has the copied data and answers a question about it, and merging a PR redeploys it.

## Future (high level)

### Phase 17 — Deploy the MCP server
- Open the deployed backend's MCP server to other people, who connect with their own token. Decide first whether access must be limited: login needs only an email.
- Add an `ask_knowledge_base` tool, using the Questions service.
