# Phase 2 — Links API (full CRUD): Requirements

## Context
- **Roadmap phase:** Phase 2 — Links API (full CRUD) (see [`../roadmap.md`](../roadmap.md)).
- **Branch:** `feature/phase-2-links-api` (from `main` @ `10a4cff`, which has Phase 1 merged).
- **Governing specs:** [`../mission.md`](../mission.md), [`../tech-stack.md`](../tech-stack.md).

Phase 1 delivered the FastAPI app, the database wiring, Alembic, the `users` table, email-only JWT auth (`get_current_user`) and the pytest fixtures. This phase adds the core of the product: a `links` table and a full CRUD API, scoped to the signed-in user. Phase 3 (frontend) consumes this API, and Phases 7–9 (RAG, ask, MCP) reuse `link_service` and the `status` field.

## Goal
A signed-in user can create, list, read, replace, partially update and delete **their own** links through `/api/links`. Another user's links are invisible (`404`), a duplicate URL returns `409`, and an invalid URL returns `422`. Everything is covered by pytest against the Postgres test database.

## Scope

### In scope
**Link model**
- `models/link.py`:
  - `LinkStatus(str, enum.Enum)`: `pending`, `processing`, `ingested`, `failed`.
  - `Link` with these columns:
    - `id`: integer PK
    - `user_id`: FK → `users.id`, `ON DELETE CASCADE`, not null
    - `url`: `String(2083)`, not null
    - `title`: `String(255)`, nullable
    - `description`: `Text`, nullable
    - `status`: native Postgres enum `link_status` storing the lower-case values, not null, default `pending` (both ORM and server default)
    - `created_at`, `updated_at`: timezone-aware, server default `now()`; `updated_at` also set to `now()` on every ORM update
  - Unique constraint `uq_links_user_id_url` on `(user_id, url)`.
- `User.links` / `Link.user` relationship (cascade delete in the ORM too).
- `models/__init__.py` exports `Link` and `LinkStatus`.
- The migration creates the enum type and the table, and its downgrade drops both.

**Schemas** (`schemas/link.py`)
- `LinkCreate`: `url: HttpUrl` (required), `title`, `description` (optional).
- `LinkReplace` (PUT): same fields and rules as `LinkCreate`. Omitted `title`/`description` become `null`.
- `LinkUpdate` (PATCH): every field optional; only the fields sent are changed. `url` may be omitted but not `null`.
- `LinkOut`: `id`, `url`, `title`, `description`, `status`, `created_at`, `updated_at`.
- Input rules, shared by all three request models:
  - Unknown fields are rejected with `422` (`extra="forbid"`). In particular clients cannot set `status`, `id` or `user_id`.
  - `title` and `description` are trimmed; an empty or whitespace-only value is stored as `null`.
  - `title` ≤ 255 characters, `description` ≤ 2000 characters (checked after trimming).
  - `url` must be an absolute `http`/`https` URL; it is stored in Pydantic's normalized form (see D2).

**Service** (`services/link_service.py`)
- `list_links(db, user)`, `get_link(db, user, link_id)`, `create_link(db, user, data)`, `update_link(db, user, link_id, data)`, `delete_link(db, user, link_id)`.
- Every query filters by `user_id`. A link that doesn't exist and a link owned by someone else both raise `LinkNotFoundError`.
- A unique-constraint violation on commit rolls back and raises `DuplicateLinkError`.
- The service knows nothing about HTTP, so later phases (RAG worker, MCP server) can reuse it.

**Router** (`routers/links.py`, registered under `/api`)
- Thin: every endpoint depends on `CurrentUser`, calls one service function and returns a `LinkOut`.
- `main.py` maps `LinkNotFoundError` → `404 {"detail": "Link not found"}` and `DuplicateLinkError` → `409 {"detail": "You have already saved this URL"}`.

**Tests** (`tests/test_links.py`): see [`validation.md`](validation.md) §3 for the required cases.

### Out of scope
- Any frontend work (Phase 3+).
- Changing `status` through the API, RAG ingestion and retry (Phase 7).
- Pagination, search, filtering, sorting options, tags (not on the roadmap for the MVP).
- Fetching page titles or metadata from the URL.
- Further URL canonicalization (stripping `www.`, tracking parameters, fragments or trailing slashes on paths).

## Decisions
| # | Decision | Rationale |
|---|----------|-----------|
| D1 | `status` is a **native Postgres enum** (`link_status`) storing the lower-case values | The DB itself rejects bad values; the stored values match the API and the mission's lifecycle table. |
| D2 | URLs are validated with Pydantic `HttpUrl` and stored as `str(url)`: scheme and host lower-cased, surrounding whitespace stripped, and a `/` added to a bare domain | `https://Example.com` and `https://example.com/` are the same link, so the `(user_id, url)` constraint catches them as duplicates. Paths and queries stay as typed, because they can be case-sensitive. |
| D3 | `url` column is `String(2083)` | Matches `HttpUrl`'s maximum length and stays under Postgres's B-tree index entry limit for the unique constraint. |
| D4 | Another user's link returns **`404`**, never `403` | As in `tech-stack.md`: it doesn't reveal that the id exists. |
| D5 | Duplicates are detected by the **unique constraint** (`IntegrityError` → `409`), not only by a pre-check | Correct under concurrent requests, one round-trip, and one code path for create, PUT and PATCH. |
| D6 | Unknown request fields return `422` (`extra="forbid"`) | Makes it explicit that `status` is not client-settable (mission: "users do not set status manually"), instead of silently ignoring it. |
| D7 | PUT replaces all editable fields (omitted `title`/`description` → `null`); PATCH changes only the fields sent | Standard HTTP semantics, matching the API table ("Replace" vs "Partial update"). |
| D8 | PATCH with `"url": null` returns `422`; `"title": null` / `"description": null` clear the field | `url` is required on a link; title and description are optional. |
| D9 | Empty/whitespace `title`/`description` are stored as `null` | One representation of "no title", which keeps the frontend simple. |
| D10 | List is ordered by `created_at DESC, id DESC` | Newest first, per the mission. `now()` is the same for every row in one transaction (the tests), so `id` breaks ties deterministically. |
| D11 | Service raises domain exceptions; `main.py` registers the handlers that turn them into `404`/`409` | Routers stay thin and the service stays HTTP-free for reuse in Phases 7–9. |
| D12 | No separate index on `links.user_id` | The unique `(user_id, url)` index already serves `WHERE user_id = ?` lookups. |
| D13 | Same URL is allowed for **different** users | Uniqueness is per user, per `tech-stack.md`. |

## API contract
All endpoints require `Authorization: Bearer <jwt>`; without a valid token they return `401` (Phase 1 behaviour).

`LinkOut`:
```json
{
  "id": 1,
  "url": "https://example.com/",
  "title": "Example",
  "description": null,
  "status": "pending",
  "created_at": "2026-12-21T19:00:00Z",
  "updated_at": "2026-12-21T19:00:00Z"
}
```

| Method | Path | Request body | Success | Errors |
|--------|------|--------------|---------|--------|
| GET | `/api/links` | none | `200 [LinkOut]`, newest first, current user only | `401` |
| POST | `/api/links` | `{"url", "title"?, "description"?}` | `201 LinkOut`, `status: "pending"` | `401`, `409` duplicate, `422` invalid |
| GET | `/api/links/{id}` | none | `200 LinkOut` | `401`, `404` missing or not owned, `422` non-integer id |
| PUT | `/api/links/{id}` | `{"url", "title"?, "description"?}` | `200 LinkOut` | `401`, `404`, `409`, `422` |
| PATCH | `/api/links/{id}` | any subset of `{"url", "title", "description"}` | `200 LinkOut` | `401`, `404`, `409`, `422` |
| DELETE | `/api/links/{id}` | none | `204`, empty body | `401`, `404` |
