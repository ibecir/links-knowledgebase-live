# Phase 2 — Links API (full CRUD): Plan

Work on branch `feature/phase-2-links-api`. All paths are relative to `backend/` unless noted otherwise. See [`requirements.md`](requirements.md) for scope and decisions.

## 1. Link model & migration
1.1 `app/models/link.py`:
   - `LinkStatus(str, enum.Enum)` with `pending`, `processing`, `ingested`, `failed`.
   - `Link` with the columns from the requirements. `status` uses `Enum(LinkStatus, name="link_status", values_callable=...)`.
   - `UniqueConstraint("user_id", "url", name="uq_links_user_id_url")`.
1.2 Add `User.links` (`cascade="all, delete-orphan"`, `passive_deletes=True`) and `Link.user`.
1.3 `app/models/__init__.py`: export `Link` and `LinkStatus`.
1.4 `alembic revision --autogenerate -m "create links table"`. Review it:
   - keep only `links`
   - the downgrade must also drop the `link_status` type
1.5 `alembic upgrade head`, then `\d links` and `\dT+ link_status` in `psql` to confirm.
1.6 `alembic downgrade -1 && alembic upgrade head` to prove it is reversible.

## 2. Schemas
2.1 `app/schemas/link.py`:
   - a shared base config with `extra="forbid"`
   - a `before` validator that trims `title`/`description` and turns empty strings into `None`
   - `LinkCreate`, `LinkReplace`, `LinkUpdate`, `LinkOut` (`from_attributes=True`)
2.2 `LinkUpdate` rejects an explicit `"url": null`.

## 3. Service
3.1 `app/services/link_service.py`:
   - `LinkNotFoundError`, `DuplicateLinkError`
   - a private `_commit(db)` that turns `IntegrityError` into `DuplicateLinkError` after a rollback
   - `list_links`, `get_link`, `create_link`, `update_link`, `delete_link`, all filtered by `user_id`
3.2 `update_link` takes a dict of the fields to change, so PUT and PATCH share it:
   - PUT passes `model_dump()` (all fields)
   - PATCH passes `model_dump(exclude_unset=True)`

## 4. Router & error handlers
4.1 `app/routers/links.py`: the six endpoints, each with `response_model` and the status codes from the contract.
4.2 `app/main.py`:
   - include the links router under `/api`
   - register exception handlers for `LinkNotFoundError` (`404`) and `DuplicateLinkError` (`409`)
4.3 Manual check in `/docs`: login, authorize, then run every endpoint.

## 5. Tests
5.1 `tests/test_links.py` with helpers for logging in and creating links. Cover every case in [`validation.md`](validation.md) §3.
5.2 `pytest -q` passes. Run it twice, to prove isolation.

## 6. Docs
6.1 `specs/tech-stack.md`: note the URL normalization, the length limits and the `extra="forbid"` rule in the data model section.
6.2 Mark Phase 2 done in `specs/roadmap.md` once every check passes.

## 7. Validate & commit
7.1 Run every check in [`validation.md`](validation.md).
7.2 Commit on the branch: `Phase 2: links API with full CRUD`.
