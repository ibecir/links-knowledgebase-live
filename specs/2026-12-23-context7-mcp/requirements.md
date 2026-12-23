# Phase 11 — Library docs with Context7 MCP: Requirements

## Context
- **Roadmap phase:** Phase 11 (see [`../roadmap.md`](../roadmap.md)).
- **Branch:** `feature/phase-11-context7-mcp` (from `feature/phase-10-playwright-mcp`, which is not merged yet).
- **Governing specs:** [`../mission.md`](../mission.md), [`../tech-stack.md`](../tech-stack.md).

Code is written from the model's memory of each library, which can be out of date.

## Goal
Every feature is checked against the current docs of the libraries it uses, after it is implemented and before `/ui-check`.

## Scope

### In scope
- Context7 MCP in the project's `.mcp.json`, with the API key kept out of the repo.
- A check of the whole codebase against the docs, with fixes for the findings in A and B.
- The `/docs-check` skill, and the workflow rule in `CLAUDE.md`.

### Out of scope
- New dependencies, and changes to what the app does.
- Rewriting the forms to React 19 form actions.
- Changing the n8n workflows.

## Findings of the first check

### A. Defects
| # | Problem | Fix |
|---|---------|-----|
| A1 | Unexpected `500`s have no CORS header, so the browser hides them and the UI says "Cannot reach the server". Starlette runs the `Exception` handler outside added middleware. | Wrap the whole app in `CORSMiddleware`, as the Starlette docs recommend |
| A2 | An id above 2,147,483,647 returns `500`, in paths and as `team_id` when sharing | One `DbId` type with the column's range; `422` |
| A3 | A NUL character in a title, description or team name is accepted, then refused by Postgres | Refuse it in the schemas; `422` |
| A4 | A `%` in `DATABASE_URL`, e.g. in an escaped password, breaks Alembic | Double it for `set_main_option`, as the Alembic docs describe |

### B. Small updates
| # | Change | Why |
|---|--------|-----|
| B1 | No `response_model=` where it repeats the return type | FastAPI uses the return type |
| B2 | No `db.refresh()` after inserts | SQLAlchemy fetches defaults with `RETURNING` on insert (not on update) |
| B3 | `JWT_SECRET` needs at least 32 characters | PyJWT's minimum for HS256; shorter keys only warn |
| B4 | `StrEnum`, and `Self` for model validators | Current Python and Pydantic style; stored values unchanged |
| B5 | No scheme check after `HTTPBearer` | It already returns `None` for other schemes |
| B6 | Cleanup in the effect of `EmailLinkPage` | React: a page that was left must not act on the result |
| B7 | Persist only `user` and `token` | Zustand's `partialize` |
| B8 | A test that runs Alembic's `check` | Finds model changes without a migration |
| B9 | psycopg 3.3.11, zustand 5.1.1, `@vitejs/plugin-react` 6.4.0, oxlint 1.99.0 | The rest was already at the latest version |

### C. Left alone
`/docs-check` does not report these again.
| Subject | Reason |
|---------|--------|
| React 19 form actions | `onSubmit` is still supported; a rewrite of every form brings users little |
| React Compiler, a data-fetching library | New dependencies |
| Alembic naming convention | Would mean renaming existing constraints |
| `api.js` and `authStore.js` import each other | Works: neither uses the other while loading |
| Checking the n8n node versions one by one | The versions in use still work, and SQL already uses query parameters |

## Decisions
| # | Decision | Rationale |
|---|----------|-----------|
| D1 | Fix the defects and the small updates | Your decision |
| D2 | `/docs-check` fixes small, clear findings and reports the rest | Your decision; the same as `/ui-check` |
| D3 | A workflow rule plus a skill starts the check, with no hook | As in Phase 10: once per finished feature |
| D4 | The hosted server over HTTP | Nothing to install. Its version cannot be pinned, but the docs it serves change anyway |
| D5 | `.mcp.json` names `CONTEXT7_API_KEY`; the value is on each developer's machine | No secrets in the repo |
| D6 | Queries never contain project code, names or secrets | They are sent to an outside service |
