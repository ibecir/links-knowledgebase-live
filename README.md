# Link Manager

Link Manager is a personal place to save the links that matter to you. Each user signs in with just their email and manages their own links (add, view, edit, delete). They can create teams and share a link with any number of people and teams, as "can view" or "can edit". In the Questions tab they ask about the content of their own links, and local AI models answer. AI assistants can manage a user's links through the app's own MCP server.

- **Backend:** Python, FastAPI, SQLAlchemy, Alembic, PostgreSQL (`backend/`)
- **Frontend:** React, Vite, Zustand (`frontend/`)
- **Sign-in:** email only, no password. The backend creates the user on first login and returns a JWT.

## Specs
- [Mission](specs/mission.md): what we're building and why
- [Tech stack](specs/tech-stack.md): technologies, structure and rules
- [Roadmap](specs/roadmap.md): implementation phases

## Running locally

### 1. Prerequisites
- **Python 3.13** (3.12+ works)
- **Node.js 22.22+** with npm
- **PostgreSQL 16+**, running locally. On macOS: `brew install postgresql@17 && brew services start postgresql@17`.
- **pgvector**, the PostgreSQL extension that stores embeddings. On macOS: `brew install pgvector` (for `postgresql@17` and newer; for older versions see [its install guide](https://github.com/pgvector/pgvector#installation)).
- **[Ollama](https://ollama.com/download)** with the two models, for the Questions tab: `ollama pull nomic-embed-text && ollama pull llama3.2`. Everything else works without it.

### 2. Databases
```bash
createdb linkknoledgebase          # the app's database
createdb linkknoledgebase_test     # used only by pytest (migrated automatically, each test rolled back)
```

### 3. Backend (http://localhost:8000)
```bash
cd backend
python3.13 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```
Edit `backend/.env`:
- `DATABASE_URL` / `TEST_DATABASE_URL`: your Postgres user. With Homebrew this is usually your macOS username with no password, e.g. `postgresql+psycopg://<you>@localhost:5432/linkknoledgebase`.
- `JWT_SECRET`: a long random string, e.g. the output of `python -c "import secrets; print(secrets.token_urlsafe(48))"`.

Then create the tables and start the API. The first migration run also enables pgvector, which needs a Postgres superuser (the default with Homebrew):
```bash
alembic upgrade head
uvicorn app.main:app --reload      # API docs at http://localhost:8000/docs
```
Check it: `curl http://localhost:8000/api/health` returns `{"status":"ok"}`.

### 4. Frontend (http://localhost:5173)
In a second terminal:
```bash
cd frontend
npm install
cp .env.example .env               # VITE_API_BASE_URL=http://localhost:8000/api
npm run dev
```
Open http://localhost:5173, enter any email to sign in, and start adding links.

**Questions:** when you save a link in the app, its page is read and the link turns `ingested`; then you can ask about it in the **Questions** tab. Links that are still `pending` (saved before this feature, or by an AI assistant) or `failed` have an **Ingest** button; **Re-ingest** reads the page again after it changed. Only your own links are searched. Pages behind a login, pages built with JavaScript, and PDFs cannot be read. The models are small, so check the sources under the answer.

### 5. Checks
```bash
cd backend && source .venv/bin/activate && pytest   # API tests (needs linkknoledgebase_test)
cd frontend && npm run lint && npm run build        # lint + production build
```

**Docs check:** in Claude Code, `/docs-check` runs after every new feature, before the UI check. Claude compares the new code with the current docs of the libraries through Context7 MCP, fixes small findings and reports the rest. `/docs-check all` checks the whole codebase. It needs a free API key from https://context7.com/dashboard, in `.claude/settings.local.json` (never commit it):
```json
{ "env": { "CONTEXT7_API_KEY": "<your key>" } }
```
Restart Claude Code afterwards, and approve the `context7` server when it asks.

**UI check:** in Claude Code, run `/ui-check` after every new feature. Claude uses the app in a real browser through Playwright MCP, and checks that existing features still work and that every screen fits phones. It needs Google Chrome, and runs on its own copy of the app (ports 8001 and 5174) with a temporary database. The first time, approve the `playwright` server from `.mcp.json` when Claude Code asks.

### 6. Link checks and share emails with n8n (optional)
n8n workflows find broken links, email their owners, check links in a Google Sheet, and email people when a link is shared with them. See [`n8n/README.md`](n8n/README.md).

In Claude Code, `/sheet-report <sheet url> [tab name]` checks the links in a Google Sheet. It needs an n8n access token in `.claude/settings.local.json`; [how to set it up](n8n/README.md#google-sheet-report-from-claude-code).

### 7. Links from an AI assistant (MCP, optional)
The backend has its own MCP server at `http://localhost:8000/mcp`, with four tools: `create_link`, `read_links`, `update_link` and `delete_link`. An assistant can do what the token's user can do in the app, no more.

1. With the backend running, get a token for your email. A new email creates a new user, so check the spelling:
   ```bash
   curl -s http://localhost:8000/api/auth/login -H 'Content-Type: application/json' \
     -d '{"email": "you@example.com"}' | python3 -c 'import json, sys; print(json.load(sys.stdin)["access_token"])'
   ```
2. **Claude Code in this project:** add it to `env` in `.claude/settings.local.json` (never commit it), restart Claude Code, and approve the `link-manager` server when it asks:
   ```json
   { "env": { "LINK_MANAGER_TOKEN": "<your token>" } }
   ```
   **Other coding tools:** add a streamable HTTP server with that URL and the header `Authorization: Bearer <your token>`.

Treat the token like a password: it gives full access to that user's links. It works for 7 days (`JWT_EXPIRE_MINUTES`); after that the server answers `401`, and you repeat the steps.

**Deploying it later:** the MCP server is deployed with the backend. It needs HTTPS and `MCP_PUBLIC_HOST` set to the public hostname; other hosts are refused with `421`. Behind a proxy, start uvicorn with `--proxy-headers --forwarded-allow-ips=<proxy address>`. It keeps nothing between requests, so `--workers` can be any number. Decide first who may reach it: login needs only an email, so anyone who knows a user's email can get a token for them.

In Claude Code, `/add-link <title> <url>` saves a link, for example `/add-link AI Driven SE https://context7.com/python/cpython`.

## Configuration
| File | Variable | Default | Purpose |
|------|----------|---------|---------|
| `backend/.env` | `DATABASE_URL` | `postgresql+psycopg://postgres:postgres@localhost:5432/linkknoledgebase` | App database |
| | `TEST_DATABASE_URL` | `…/linkknoledgebase_test` | Database for `pytest` |
| | `JWT_SECRET` | none (required) | Signs the session tokens; at least 32 characters |
| | `JWT_ALGORITHM` | `HS256` | JWT algorithm |
| | `JWT_EXPIRE_MINUTES` | `10080` (7 days) | Session length; after it expires the user signs in again |
| | `FRONTEND_ORIGIN` | `http://localhost:5173` | Origin allowed by CORS, and where share emails link to |
| | `N8N_SHARE_WEBHOOK_URL` | empty | n8n webhook that emails people about shared links; empty sends none |
| | `N8N_WEBHOOK_SECRET` | empty | Sent with every webhook call; required when the URL is set |
| | `AI_BASE_URL`, `AI_API_KEY` | `http://localhost:11434/v1`, empty | OpenAI-style API for the Questions tab: the local Ollama, or for example OpenRouter |
| | `AI_EMBED_MODEL`, `AI_CHAT_MODEL` | `nomic-embed-text:latest`, `llama3.2:latest` | Models it uses. After changing the embedding model, ingest every link again |
| | `MCP_PUBLIC_HOST` | empty | Public hostname of the MCP server once deployed; empty accepts only localhost |
| `frontend/.env` | `VITE_API_BASE_URL` | `http://localhost:8000/api` | Where the frontend calls the API |

If you run the frontend on another port or host, set `FRONTEND_ORIGIN` to match and restart the backend.

## Deployment
The backend and frontend run on Render, the database on DigitalOcean. Every merge to `main` is tested and deployed by GitHub Actions. See [`infra/README.md`](infra/README.md).

## Troubleshooting
- **`extension "vector" is not available`:** install pgvector for the PostgreSQL version that is running (`psql -c "select version()"`).
- **"The AI models are not available right now":** start Ollama, and check that `ollama list` shows `nomic-embed-text:latest` and `llama3.2:latest`. If Ollama is not on this machine, set `AI_BASE_URL`.
- **`role "postgres" does not exist` / connection refused:** fix the user in `DATABASE_URL` (see step 3) and make sure Postgres is running (`pg_isready`).
- **The frontend says "Cannot reach the server":** the backend is not running, or `VITE_API_BASE_URL` points to the wrong place. Restart `npm run dev` after changing `.env`.
- **Requests fail with a CORS error in the browser console:** `FRONTEND_ORIGIN` does not match the URL the frontend runs on.
- **You get sent back to the login page:** your session expired or `JWT_SECRET` changed. Sign in again.
