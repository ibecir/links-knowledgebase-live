# Phase 0 — Repo skeleton: Requirements

## Context
- **Roadmap phase:** Phase 0 — Repo skeleton (see [`../roadmap.md`](../roadmap.md)).
- **Branch:** `feature/phase-0-repo-skeleton` (from `main` @ `0216aca Constitution of SDD`).
- **Governing specs:** [`../mission.md`](../mission.md), [`../tech-stack.md`](../tech-stack.md).

The repository has only the constitution (`specs/`) so far. Before any backend or frontend code is written, the repo needs the folder structure from `tech-stack.md`, sensible git ignores, and entry-point docs for humans (README) and AI agents (CLAUDE.md).

## Goal
The repository structure matches `tech-stack.md` so that every later phase only **adds files into existing folders**, never restructures them.

## Scope

### In scope
**Backend** (Python packages get an empty `__init__.py`; other folders get `.gitkeep`):
```
backend/
├── alembic/.gitkeep
├── app/
│   ├── __init__.py
│   ├── models/__init__.py
│   ├── schemas/__init__.py
│   ├── routers/__init__.py
│   └── services/__init__.py
└── tests/__init__.py
```

**Frontend:**
```
frontend/
└── src/
    ├── components/.gitkeep
    ├── pages/.gitkeep
    ├── hooks/.gitkeep
    ├── services/.gitkeep
    └── context/.gitkeep
```

**Root files:**
- `.gitignore` — a single root file (see Decisions).
- `README.md` — a short placeholder.
- `CLAUDE.md` — a guide for AI agents.

### Out of scope
These belong to later phases and **must not** be created in Phase 0:
- `backend/app/main.py`, `config.py`, `database.py`, `backend/requirements.txt`, `backend/alembic.ini` and Alembic env files (Phases 1–2).
- `frontend/package.json`, `index.html`, `src/App.jsx`, `src/services/api.js`, any Vite config (Phases 8–9).
- Any `.env.example` file (Phases 1, 8, 13).
- Installing dependencies, creating virtualenvs, creating the database.

## Decisions
| # | Decision | Rationale |
|---|----------|-----------|
| D1 | Create every folder from `tech-stack.md` now, with placeholder files | Git cannot track empty folders; the structure is visible and reviewable from day one. |
| D2 | Python package folders get an empty `__init__.py`, not `.gitkeep` | They need to be importable packages anyway; no placeholder to delete later. |
| D3 | `backend/alembic/` gets `.gitkeep` | Reserves the folder. **Note for Phase 2:** `alembic init` refuses a non-empty folder, so delete `.gitkeep` first. |
| D4 | One root `.gitignore` | Simpler than per-service files for a small monorepo. |
| D5 | README is a stub until Phase 13 | Nothing runs yet; full run instructions are written when they can be tested. |
| D6 | Add `CLAUDE.md` | AI agents working on later phases read the constitution and follow the phase workflow consistently. |

## Content requirements

### `.gitignore`
Sections for:
- **Python:** `.venv/`, `venv/`, `__pycache__/`, `*.py[cod]`, `.pytest_cache/`, `.coverage`, `htmlcov/`, `*.egg-info/`
- **Node:** `node_modules/`, `dist/`, `*.log`, `.vite/`
- **Environment:** `.env`, `.env.*`, with `!.env.example` so sample env files stay tracked
- **OS/editor:** `.DS_Store`, `Thumbs.db`, `.vscode/`, `.idea/`, `*.swp`

### `README.md` (stub)
- Project title "Link Manager".
- One-paragraph description (save links per user; later RAG knowledge base and MCP tool).
- Links to `specs/mission.md`, `specs/tech-stack.md`, `specs/roadmap.md`.
- A note: "Run instructions will be added in Phase 13."

### `CLAUDE.md`
- **Read first:** `specs/mission.md`, `specs/tech-stack.md`, `specs/roadmap.md`.
- **Non-negotiables:** FastAPI + SQLAlchemy + Pydantic + Alembic; React + Vite + Zustand; PostgreSQL; warm Google palette; email-only JWT login.
- **Constraints:** no password auth/OAuth, no complex state libraries, no over-engineering, clean functional UI.
- **Workflow:**
  - One roadmap phase per branch, named `feature/phase-N-short-name`.
  - Each phase has `specs/YYYY-MM-DD-feature-name/` with `requirements.md`, `plan.md` and `validation.md`.
  - Implement only the current phase.
  - Mark the phase done in `roadmap.md` when `validation.md` passes.
