# Link Manager

Link Manager is a personal place to save the links that matter to you. Each user signs in with just their email and manages their own links (add, view, edit, delete). They can create teams and share a link with any number of people and teams, as "can view" or "can edit". In the Questions tab they ask about the content of their own links, and AI models answer. AI assistants can manage a user's links through the app's own MCP server.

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
- **An [OpenRouter](https://openrouter.ai/settings/keys) API key**, for the Questions tab. Free: only free models are used. Everything else works without it.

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
- `OPENROUTER_API_KEY`: your OpenRouter key. In its [privacy settings](https://openrouter.ai/settings/privacy), allow free models that may train on your data; most free models need this. The text of your saved pages and your questions are sent to them.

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

**Questions:** when you save a link in the app, its page is read and the link turns `ingested`; then you can ask about it in the **Questions** tab. Links that are still `pending` (saved before this feature, or by an AI assistant) or `failed` have an **Ingest** button; **Re-ingest** reads the page again after it changed. Only your own links are searched. Pages behind a login, pages built with JavaScript, and PDFs cannot be read. The models can be wrong, so check the sources under the answer.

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

**On the deployed app** the MCP server is closed: it accepts only requests to localhost. Opening it (Phase 17) needs HTTPS and `MCP_PUBLIC_HOST` set to the public hostname; other hosts are refused with `421`. Behind a proxy, start uvicorn with `--proxy-headers --forwarded-allow-ips=<proxy address>`. It keeps nothing between requests, so `--workers` can be any number. Decide first who may reach it: login needs only an email, so anyone who knows a user's email can get a token for them.

In Claude Code, `/add-link <title> <url>` saves a link, for example `/add-link AI Driven SE https://context7.com/python/cpython`.

## Configuration
| File | Variable | Default | Purpose |
|------|----------|---------|---------|
| `backend/.env` | `DATABASE_URL` | `postgresql+psycopg://postgres:postgres@localhost:5432/linkknoledgebase` | App database |
| | `TEST_DATABASE_URL` | `…/linkknoledgebase_test` | Database for `pytest` |
| | `DIGITALOCEAN_DATABASE_URL` | empty | Only for `scripts/copy_db_to_digitalocean.sh`; the app does not use it |
| | `JWT_SECRET` | none (required) | Signs the session tokens; at least 32 characters |
| | `JWT_ALGORITHM` | `HS256` | JWT algorithm |
| | `JWT_EXPIRE_MINUTES` | `10080` (7 days) | Session length; after it expires the user signs in again |
| | `FRONTEND_ORIGIN` | `http://localhost:5173` | Origin allowed by CORS, and where share emails link to |
| | `OPENROUTER_API_KEY` | empty | Key for the AI models; without it, ingesting and questions answer `503` |
| | `N8N_SHARE_WEBHOOK_URL` | empty | n8n webhook that emails people about shared links; empty sends none |
| | `N8N_WEBHOOK_SECRET` | empty | Sent with every webhook call; required when the URL is set |
| | `MCP_PUBLIC_HOST` | empty | Public hostname of the MCP server once deployed; empty accepts only localhost |
| `frontend/.env` | `VITE_API_BASE_URL` | `http://localhost:8000/api` | Where the frontend calls the API |

If you run the frontend on another port or host, set `FRONTEND_ORIGIN` to match and restart the backend.

## Deploying
The live app: the database on DigitalOcean, the backend and the frontend on Render's free plan. You do steps 1–4 once. After that, every merge to `main` redeploys the app through GitHub Actions.

**Before you start**
- The app will be public, and login needs only an email: anyone who knows a user's email can sign in as them.
- The database is paid; the rest is free. The free backend sleeps after 15 minutes without visitors, and the next visit takes about a minute.
- n8n is not deployed: the live app sends no share emails and does not check links every day.
- **This repo is public.** Never commit `backend/.env` or `terraform/terraform.tfstate` (git ignores both), and never paste keys or connection strings into an AI chat.

### 1. Copy the database to DigitalOcean
1. In DigitalOcean: **Create → Databases → PostgreSQL 17**, region **Frankfurt**, the smallest plan.
2. In the cluster, on **Network Access**, add your computer's IP address as a trusted source.
3. Bring your local database up to date, and check in the app that your links are `ingested`:
   ```bash
   cd backend && source .venv/bin/activate && alembic upgrade head && cd ..
   ```
4. In the cluster's **Connection details**, choose the public network, user `doadmin`, database `defaultdb`, and copy the **connection string**.
5. Paste it into `backend/.env`, which git ignores, in your editor:
   ```
   DIGITALOCEAN_DATABASE_URL=postgresql://doadmin:...@...:25060/defaultdb?sslmode=require
   ```
6. In a terminal, in the project folder, run the script. It never prints the connection strings:
   ```bash
   ./scripts/copy_db_to_digitalocean.sh
   ```
   It creates the database `linkknoledgebase` and prints the number of rows in every table.

Running it again **replaces everything** on DigitalOcean with your local data, including what people added on the live app. It asks first.

### 2. Create the backend and the frontend on Render
The code must be on `main` first. You need [Terraform](https://developer.hashicorp.com/terraform/install) 1.9+.
1. In Render, create an API key under **Account Settings → API Keys**. Your workspace id is on the workspace's **Settings** page; it starts with `tea-` or `usr-`.
2. Give Terraform access, for this terminal only. The key is not shown while you paste it:
   ```bash
   cd terraform
   read -rs RENDER_API_KEY && export RENDER_API_KEY
   export RENDER_OWNER_ID=tea-...
   ```
3. Create both services. `plan` must say **2 to add**:
   ```bash
   terraform init
   terraform plan
   terraform apply
   ```
   At the end it prints `backend_url` and `frontend_url`. If it warns that the frontend got another address, do what the warning says.
4. Keep `terraform.tfstate`: without it Terraform no longer knows these services.

**If `apply` fails with `log stream overrides … forbidden`:** this is [a bug in Render's provider](https://github.com/render-oss/terraform-provider-render/issues/126), and the backend was created anyway. Do not apply again as it is. In `main.tf` delete the `render_web_service` block and write the backend's address from the Render dashboard into `VITE_API_BASE_URL`; delete `backend_url` in `outputs.tf`; then apply again for the frontend.

### 3. Let Render reach the database
The backend's first deploy fails: it has no secrets yet, and DigitalOcean does not know it.
1. In Render, open the backend and choose **Connect → Outbound**.
2. Add every IP range listed there to the cluster's trusted sources in DigitalOcean.

### 4. Put the secrets in GitHub
GitHub is where the live app's secrets are managed. Every deploy copies them to the backend on Render, which needs them to run.

1. Save the first three; each command asks for its value and does not show it:
   ```bash
   gh secret set RENDER_API_KEY
   gh secret set DATABASE_URL
   gh secret set OPENROUTER_API_KEY
   ```
   `RENDER_API_KEY` is the key from step 2. `DATABASE_URL` is the connection string from step 1 with `/linkknoledgebase` instead of `/defaultdb`: `postgresql://doadmin:<password>@<host>:25060/linkknoledgebase?sslmode=require`.
2. The key that signs the sessions is random, and nobody needs to see it. Changing it signs everyone out:
   ```bash
   openssl rand -base64 48 | gh secret set JWT_SECRET
   ```
3. Start a deploy, or use **Actions → Deploy → Run workflow** on GitHub:
   ```bash
   gh workflow run deploy.yml
   ```
4. When the workflow is green, open `frontend_url` and sign in with your email.

### Later
- **Redeploy:** merge a PR. A green workflow means that both services are live. If a deploy fails, the workflow is red, the log is in Render, and the previous version stays online.
- **Change a secret** (e.g. a new database password): set it again in GitHub, then `gh workflow run deploy.yml`. A change made in Render is overwritten by the next deploy.
- **Change another setting of the backend:** in the Render dashboard, under **Environment**. Terraform cannot change free backends ([bug](https://github.com/render-oss/terraform-provider-render/issues/80)), so it ignores them after creating them.
- **Change the frontend:** edit `terraform/main.tf`, then `terraform apply`.
- **Remove everything on Render:** `terraform destroy`. Delete the database cluster in DigitalOcean by hand; it costs money until you do.

## Troubleshooting
- **`extension "vector" is not available`:** install pgvector for the PostgreSQL version that is running (`psql -c "select version()"`).
- **"The AI models are not available right now":** the backend's log has the reason. Usual ones: `OPENROUTER_API_KEY` is empty; the free limit is used up (`429`; 20 requests a minute, 50 a day); or free models are not allowed in the [privacy settings](https://openrouter.ai/settings/privacy) (`404`, "data policy").
- **`role "postgres" does not exist` / connection refused:** fix the user in `DATABASE_URL` (see step 3) and make sure Postgres is running (`pg_isready`).
- **The frontend says "Cannot reach the server":** the backend is not running, or `VITE_API_BASE_URL` points to the wrong place. Restart `npm run dev` after changing `.env`.
- **Requests fail with a CORS error in the browser console:** `FRONTEND_ORIGIN` does not match the URL the frontend runs on.
- **You get sent back to the login page:** your session expired or `JWT_SECRET` changed. Sign in again.
