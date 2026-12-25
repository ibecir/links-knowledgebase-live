# Tech Stack — Link Manager

> **Non-negotiable:** Python + FastAPI backend, React + Vite frontend, PostgreSQL database, warm Google color palette.

## Overview
| Layer     | Choice                                                                 |
|-----------|------------------------------------------------------------------------|
| Backend   | Python 3.13 (3.12+ supported), FastAPI, Uvicorn                        |
| ORM / DB  | SQLAlchemy 2.x, PostgreSQL 16+ (installed locally; DigitalOcean Managed PostgreSQL in production), Alembic migrations, psycopg 3 driver |
| Validation| Pydantic v2, pydantic-settings (config)                               |
| Auth      | Email-only login, stateless JWT (PyJWT, HS256)                         |
| MCP server| Official MCP Python SDK (`mcp` 2.x), streamable HTTP, inside the backend |
| RAG       | pgvector in the same PostgreSQL, free models through OpenRouter: `nvidia/nemotron-3.5-embed-1b:free` (embeddings) and `google/gemma-4-31b-it:free` (answers), BeautifulSoup |
| Deployment | Render free plan, created with Terraform and redeployed by GitHub Actions |
| Tests     | pytest + FastAPI `TestClient` (httpx2), separate Postgres test database |
| Frontend  | React + Vite (JavaScript/JSX), React Router (`react-router` package), oxlint |
| State     | Zustand (user/auth state)                                              |
| Automation| n8n 3.x (local, in Docker) for scheduled link checks, share notifications, Google Sheets and Gmail |
| Styling   | Plain CSS with CSS variables — warm Google palette, no UI framework    |

---

## Backend

### Structure
```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI app, CORS, router registration, error handlers, the /mcp route
│   ├── mcp_server.py    # MCP server: token check and the four link tools
│   ├── errors.py        # Service exceptions with their status code and message (API and MCP)
│   ├── config.py        # Settings (pydantic-settings, reads .env)
│   ├── dependencies.py  # Shared FastAPI dependencies (get_current_user)
│   ├── database.py      # SQLAlchemy engine, SessionLocal, Base, get_db dependency
│   ├── models/          # SQLAlchemy models (user.py, link.py, link_embedding.py, team.py, link_share.py)
│   ├── schemas/         # Pydantic request/response schemas
│   ├── routers/         # Thin HTTP layer (auth.py, links.py, shares.py, teams.py, questions.py, health.py)
│   └── services/        # Business logic (auth_service.py, link_service.py, share_service.py, team_service.py, notification_service.py, rag_service.py)
├── alembic/             # Migrations
├── alembic.ini
├── tests/               # pytest (conftest.py runs against TEST_DATABASE_URL)
├── requirements.txt
└── .env.example
```

### Rules
- **All responses are JSON**, including errors. Error shape: `{"detail": "<message>"}` (FastAPI's default; validation errors keep FastAPI's 422 list format).
- **Meaningful HTTP status codes:** `200` OK, `201` created, `204` deleted, `400` bad request, `401` missing/invalid token, `403` visible to the user but not allowed (e.g. editing a view-only link), `404` not found (also for a link or team the user has no access to), `409` duplicate, `422` validation error, `503` the AI models are not available.
- **Pydantic** for every request body and response. The return type of the endpoint is the response model; `response_model=` only when they differ.
- **SQLAlchemy** as the ORM; no raw SQL in routers.
- **CORS middleware** allows the frontend origin from `FRONTEND_ORIGIN` (default `http://localhost:5173`).
- Routers stay thin; business logic lives in `services/`.
- Schema changes only via **Alembic** migrations — no `Base.metadata.create_all()` in application code.

### Authentication (no passwords)
- `POST /api/auth/login` body `{ "email": "user@example.com" }` → get-or-create the user → `200 { "access_token", "token_type": "bearer", "user": { "id", "email" } }`.
- JWT: HS256, `sub` = user id (as a string), `exp` = now + `JWT_EXPIRE_MINUTES` (default 7 days). Signed with `JWT_SECRET`. No refresh tokens: on expiry the API returns `401` and the user logs in again.
- `get_current_user` dependency reads `Authorization: Bearer <token>`; invalid/expired/missing → `401`.
- `GET /api/auth/me` → current user.
- Emails are normalized (trimmed, lower-cased) and validated (`EmailStr`).

### API
| Method | Path                 | Description                     | Success |
|--------|----------------------|---------------------------------|---------|
| GET    | `/api/health`        | Health check                    | 200     |
| POST   | `/api/auth/login`    | Email login, returns JWT        | 200     |
| GET    | `/api/auth/me`       | Current user                    | 200     |
| GET    | `/api/links`         | List current user's own links   | 200     |
| POST   | `/api/links`         | Create link (status `pending`)  | 201     |
| GET    | `/api/links/{id}`    | Get one link                    | 200     |
| PUT    | `/api/links/{id}`    | Replace url/title/description   | 200     |
| PATCH  | `/api/links/{id}`    | Partial update                  | 200     |
| DELETE | `/api/links/{id}`    | Delete link                     | 204     |
| POST   | `/api/links/{id}/ingest` | Read the page into the knowledge base; returns the link with its new `status` | 200 |
| POST   | `/api/questions`     | Answer a question from the user's own links | 200 |
| GET    | `/api/links/shared`  | List links shared with me       | 200     |
| GET    | `/api/links/{id}/shares` | List a link's shares        | 200     |
| POST   | `/api/links/{id}/shares` | Share with a user or team   | 201     |
| PATCH  | `/api/links/{id}/shares/{share_id}` | Change the permission | 200 |
| DELETE | `/api/links/{id}/shares/{share_id}` | Stop sharing     | 204     |
| GET    | `/api/teams`         | List teams I belong to, with members | 200 |
| POST   | `/api/teams`         | Create a team                   | 201     |
| PATCH  | `/api/teams/{id}`    | Rename a team                   | 200     |
| DELETE | `/api/teams/{id}`    | Delete a team                   | 204     |
| POST   | `/api/teams/{id}/members` | Add a member by email      | 201     |
| DELETE | `/api/teams/{id}/members/{user_id}` | Remove a member, or leave | 204 |

All `/api/links`, `/api/teams` and `/api/questions` endpoints require a valid JWT.

### Questions (RAG)
Simple hybrid RAG, modelled on [ibecir/simple-rag](https://github.com/ibecir/simple-rag). All of it is in `services/rag_service.py`.
- **Ingest:** download the page → strip the HTML → chunks of 1000 characters with 100 overlap → embeddings → `link_embeddings`. A failed ingest sets `failed` and keeps the content read before.
- **Ask:** embed the question → rank the chunks of the user's own links by `0.7 × cosine similarity + 0.3 × ts_rank_cd` → the best 5 go to the chat model → the answer and the links those chunks came from.
- **Exact search, no vector index.** pgvector filters after scanning an HNSW index, so a user's own chunks could be missed. One user's links are few enough to compare them all.
- The models are called through OpenRouter's HTTP API with `OPENROUTER_API_KEY`. Without a key, ingesting and questions answer `503` and everything else works. Only `:free` models are used.
- Changing the embedding model means a migration that deletes the stored vectors: vectors of different models cannot be compared.
- Page URLs come from users, so addresses on the local machine or a private network are refused, also after a redirect. The request goes to the address that was checked. Pages are capped in time and size.
- No database connection is held while a page or a model is being waited for.
- The app starts ingestion after a link is saved. Links saved through MCP wait for the Ingest button.

### MCP server
`http://localhost:8000/mcp`, streamable HTTP, in the same process as the API.

| Tool | Input | Result |
|------|-------|--------|
| `create_link` | `url`, `title?`, `description?` | The new link |
| `read_links` | `link_id?` | Own and shared links, newest first, or the one asked for. Each has `access` (`owner`, `edit`, `view`) and `owner_email` |
| `update_link` | `link_id`, `url?`, `title?`, `description?` | The changed link. Omitted fields stay as they are; an empty title or description is cleared |
| `delete_link` | `link_id` | A confirmation |

- Tools are a thin layer like the routers: they call `services/`, and the access rules below apply unchanged.
- Every request needs `Authorization: Bearer <JWT>`, the token from `/api/auth/login`. Otherwise `401`. No OAuth, and no OAuth metadata is published.
- A refused action is a tool error with the same message as the API. Unexpected errors are logged and never described to the client.
- Stateless with JSON responses: nothing is kept between requests, so any number of workers can serve it.
- Only requests addressed to localhost are accepted, plus `MCP_PUBLIC_HOST` when it is set.

### Access rules
| Action | Link owner | `edit` share | `view` share | No access |
|--------|------------|--------------|--------------|-----------|
| Get a link | ✓ | ✓ | ✓ | `404` |
| PUT / PATCH a link | ✓ | ✓ | `403` | `404` |
| Delete or ingest a link, manage its shares | ✓ | `403` | `403` | `404` |

| Action | Team owner | Member | Not a member |
|--------|------------|--------|--------------|
| See the team and its members, share own links with it | ✓ | ✓ | `404` |
| Rename, delete, add or remove members | ✓ | `403` | `404` |
| Leave | `400` (delete the team instead) | ✓ | `404` |

- Questions search only links the user owns, never links shared with them.
- A share reaches a user directly or through a team they belong to; the strongest permission wins.
- When a member leaves or is removed, their own links stop being shared with that team.
- Permissions are checked before a user is created for an unknown email, so a refused request creates nothing.

### Data model
- **users**: `id` (PK), `email` (unique, not null), `created_at`.
- **links**: `id` (PK), `user_id` (FK → users.id, on delete cascade), `url` (not null), `title` (nullable), `description` (nullable), `status` (enum `pending|processing|ingested|failed`, default `pending`), `created_at`, `updated_at`.
- **links** also has `health` (enum `unchecked|ok|broken|unsure`, default `unchecked`), `health_detail` (nullable, ≤ 255 chars, e.g. `404 Not Found`) and `health_checked_at` (nullable). They are read-only in the API, returned with every link, and reset when the url changes.
- **teams**: `id` (PK), `owner_id` (FK → users.id), `name` (≤ 100 chars, trimmed, not blank), `created_at`. Unique `(owner_id, name)`.
- **team_members**: `team_id` + `user_id` (composite PK, both FKs), `created_at`. The owner is also stored as a member.
- **link_shares**: `id` (PK), `link_id` (FK), `user_id` (FK, nullable), `team_id` (FK, nullable), `permission` (enum `view|edit`), `created_at`. A check constraint requires exactly one of `user_id`/`team_id`. Unique `(link_id, user_id)` and `(link_id, team_id)`.
- **link_embeddings**: `id` (PK), `link_id` (FK, indexed), `content` (one chunk of the page's text), `embedding` (`vector(2048)`), `fulltext_tokens` (`tsvector`, generated from `content`). Deleted when the link's url changes.
- Every foreign key is on delete cascade.
- Links have a unique constraint `(user_id, url)` → duplicates return `409`.
- `url` must be an absolute `http`/`https` URL (Pydantic `HttpUrl`, max 2083 chars). It is stored normalized: scheme and host lower-cased, a `/` added to a bare domain, so `https://Example.com` and `https://example.com/` are the same link.
- `title` (≤ 255 chars) and `description` (≤ 2000 chars) are trimmed; empty values are stored as `null`.
- Link request bodies reject unknown fields (`422`); clients cannot set `status`.
- `PUT` replaces url/title/description (omitted optional fields become `null`); `PATCH` changes only the fields sent.

### `.env.example`
```
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/linkknoledgebase
TEST_DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/linkknoledgebase_test
# Only for scripts/copy_db_to_digitalocean.sh
DIGITALOCEAN_DATABASE_URL=
JWT_SECRET=change-me-to-a-long-random-string
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=10080
FRONTEND_ORIGIN=http://localhost:5173
# Optional: the key for the AI models. Without it, ingesting and questions answer 503.
OPENROUTER_API_KEY=
# Optional: emails about shared links. Leave the URL empty to send none.
N8N_SHARE_WEBHOOK_URL=
N8N_WEBHOOK_SECRET=
# Optional: the public hostname of the MCP server once deployed. Empty accepts only localhost.
MCP_PUBLIC_HOST=
```

---

## Frontend

### Structure
```
frontend/
├── src/
│   ├── components/      # Reusable UI (LinkCard, LinkForm, LinkTabs, Modal, ConfirmModal, ShareModal, TeamCard, TextForm, StatusBadge, Spinner, ErrorMessage, Layout)
│   ├── pages/           # LoginPage, EmailLinkPage, LinksPage, SharedLinksPage, QuestionsPage, TeamsPage
│   ├── hooks/           # useList (fetch + loading/error state), used by useLinks, useSharedLinks, useTeams, useShares
│   ├── services/
│   │   └── api.js       # ALL API calls centralized here
│   ├── context/         # Zustand store(s): authStore.js (user + token)
│   └── App.jsx          # Routes + protected route
├── index.html
├── package.json
└── .env.example
```

### Rules
- **Zustand** for user state (`user`, `token`, `login`, `logout`), persisted to `localStorage`. No other state library.
- **Every HTTP call goes through `services/api.js`**: one `fetch` wrapper that prefixes `VITE_API_BASE_URL`, adds the `Bearer` token, parses JSON, throws readable errors from `detail`, and logs out on `401`.
- **Loading and error states** for every async operation (list, create, update, delete, login).
- **Actions open in a modal:** every form (add/edit link, new/rename team, add member, share) and every confirmation (delete, remove, leave) opens in `Modal`, built on the native `<dialog>` element. Pages and cards only show content and buttons. Errors show inside the modal, which stays open. Esc, the close button and Cancel close it; a click outside does not, so typed text is not lost. After a mutation the list is updated from the API response, without refetching.
- **Sharing:** `/` lists the user's own links and `/shared` the links shared with them, switched by tabs; `/teams` manages teams. `/open?email=…`, used in share emails, signs in as that user and goes to `/shared`. Sharing happens in a modal opened from the user's own link card. Actions the user is not allowed to do are not shown.
- **Questions:** `/questions`, in the main navigation. One question at a time, no history. The question field is on the page, not in a modal.
- **Mobile-first, responsive** layout (single column on phones, wider container on desktop).
- **Clean, minimal UI** — no unnecessary components, animations or libraries.

### `.env.example`
```
VITE_API_BASE_URL=http://localhost:8000/api
```

---

## Automation (n8n)

```
n8n/
├── workflows/           # One JSON file per workflow, the source of truth
├── setup.sql            # Database role for n8n, with only the rights it needs
└── README.md            # Import, credentials, switching workflows on
```

### Rules
- Workflows are written and versioned in the repo and imported with the n8n CLI. A change made in the n8n editor is exported back to the repo.
- **No secrets in the repo.** Workflow files refer to credentials by name; the credentials live only in n8n.
- n8n connects to Postgres as its own role, `n8n_link_manager`. It can read links and the users' id and email, and update only a link's health columns and title. Schema changes still come only from Alembic.
- The backend calls n8n in one place only: `notification_service.py` posts to the share notification webhook after a link is shared. The call runs after the response, has a short timeout, and carries a shared secret in a header. A failure is logged and never affects the share. Without a webhook URL, no call is made.
- From inside Docker, the database is at `host.docker.internal:5432`.
- Workflows are imported switched off. Scheduled ones run only after they are published in n8n.
- URLs come from users, so the checker refuses addresses on the local machine or a private network.

---

## Development tools (MCP)
MCP servers that help build and check the app. They are not part of the app and add no dependencies to it.

```
.mcp.json                # Project MCP servers, shared through the repo
.claude/skills/ui-check/
├── SKILL.md             # The steps of the check
└── servers.sh           # Starts and stops the copy of the app it runs on
.claude/skills/docs-check/
└── SKILL.md             # Checks code against the current library docs
.claude/skills/sheet-report/
└── SKILL.md             # Runs the Google Sheet report in n8n
.claude/skills/add-link/
└── SKILL.md             # Saves a link through our own MCP server
```

| Server | Use |
|--------|-----|
| Context7 (hosted, `mcp.context7.com`) | Current library docs: before writing code that uses a library, and in `/docs-check` after every new feature |
| Playwright (`@playwright/mcp`, pinned version) | `/ui-check`: uses the app in headless Chrome after every new feature |
| Link Manager (`link-manager`, our own server at `localhost:8000/mcp`) | Create, read, update and delete links from Claude Code, and `/add-link`. Needs the backend running |
| n8n (`n8n-mcp`, the local instance at `localhost:5678`) | `/sheet-report`: runs `LM · Google Sheet report` on a sheet |

### Rules
- Order after a feature is implemented: `/docs-check`, then `/ui-check`.
- Questions sent to Context7 never contain project code, names or secrets.
- `/ui-check` never touches the real data. It runs a second copy of the app: backend on `8001`, frontend on `5174`, database `linkknoledgebase_uicheck`, created at the start and dropped at the end. Share emails are off.
- It checks the existing features, the new one, and the layout at 375, 768 and 1280px.
- A check that did not run in the browser is reported as not run, never as passed.
- Screenshots go to `.playwright-mcp/`, which is not committed.
- No secrets in `.mcp.json`. It names `CONTEXT7_API_KEY`, `N8N_MCP_TOKEN` and `LINK_MANAGER_TOKEN`; the values are in `.claude/settings.local.json`, which is not committed.
- `/sheet-report` runs only when the user types it, because it writes to a sheet. It uses only the local `n8n-mcp` server, never another n8n connected to the Claude account.
- `/add-link` runs only when the user types it, because it saves a link.
- Only workflows meant to be started by Claude have MCP access switched on in n8n (`availableInMCP`).

---

## Deployment

```
scripts/copy_db_to_digitalocean.sh   # Replaces the production database with a copy of the local one
terraform/                           # The backend and the frontend on Render
.github/workflows/deploy.yml         # Starts both deploys after every push to main
```

### Rules
- The user runs the copy script and Terraform. Credentials are kept in files that are not committed (`backend/.env`), and the live app's in GitHub Actions secrets. **AI assistants never read or print these files.**
- **The repo is public.** Terraform's state is ignored by git, because it can contain secrets.
- Render never deploys by itself (`auto_deploy_trigger = "off"`). The workflow deploys through Render's API and fails when a deploy fails.
- **GitHub Actions secrets are the source of the live app's secrets:** `RENDER_API_KEY`, `DATABASE_URL`, `OPENROUTER_API_KEY` and `JWT_SECRET`. Every deploy copies the last three to the backend on Render. They are never set in Terraform or by hand in Render.
- The backend's start command runs the migrations. They must work with the version that is still running during a deploy.
- Terraform creates the backend but never updates it, because the Render provider cannot update free web services. Its settings are changed in the Render dashboard.
- Keep Terraform to one small configuration: no modules, workspaces or remote state.
- n8n is not deployed.

---

## Styling — warm Google palette
Defined once as CSS variables in a global stylesheet.

| Token              | Value     | Use                                  |
|--------------------|-----------|--------------------------------------|
| `--google-blue`    | `#4285F4` | Links, focus rings, `processing`     |
| `--google-red`     | `#EA4335` | Primary buttons, destructive, `failed` |
| `--google-yellow`  | `#FBBC05` | Highlights, `pending`                |
| `--google-green`   | `#34A853` | Success, `ingested`                  |
| `--bg`             | `#FFF8F1` | Warm cream page background           |
| `--surface`        | `#FFFFFF` | Cards, inputs                        |
| `--border`         | `#F1E4D3` | Warm borders/dividers                |
| `--text`           | `#3C3633` | Primary text (warm dark brown-grey)  |
| `--text-muted`     | `#7A6E66` | Secondary text                       |

Guidelines: rounded corners (~12px cards, ~8px inputs/buttons), soft warm shadows, system font stack, generous spacing, status shown as small colored pill badges. Keep text contrast accessible (dark text on yellow badges).

---

## Running locally
Prerequisites: Python 3.13 (3.12+), Node 22.22+, PostgreSQL 16+ with pgvector running locally, and an OpenRouter API key for the Questions tab. With Homebrew PostgreSQL, the DB user is usually your macOS username with no password.

```bash
# Database
createdb linkknoledgebase
createdb linkknoledgebase_test   # used by pytest

# Backend (http://localhost:8000, docs at /docs)
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload
pytest                       # run tests

# Frontend (http://localhost:5173)
cd frontend
npm install
cp .env.example .env
npm run dev
```

## Constraints
- **DO NOT** implement password authentication or OAuth.
- **DO NOT** add complex state management libraries.
- **DO NOT** over-engineer.
- **DO** keep the UI clean and functional over fancy.
