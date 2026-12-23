# Phase 11 — Library docs with Context7 MCP: Validation

This phase is done and can be merged when **every** check below passes.

## 1. Server
- [ ] `claude mcp list` shows `context7` as connected, using the API key.
- [ ] No key in the repo: `git grep ctx7sk` finds nothing outside this line.

## 2. Defects (tests fail before the fix and pass after)
- [ ] A1: an unexpected error returns `500` as JSON with the CORS header.
- [ ] A2: a too large link, share, team or user id returns `422`; id `0` still returns `404`.
- [ ] A3: a NUL character in a title, description or team name returns `422`.
- [ ] A4: migrations run with a `%` in the database URL.

## 3. Updates
- [ ] A `JWT_SECRET` shorter than 32 characters is refused at startup, without printing it.
- [ ] Alembic's `check` finds no difference between the models and the migrations.
- [ ] `pytest -q -W error::DeprecationWarning`, `npm run lint` and `npm run build` pass.
- [ ] No new dependencies in `package.json` or `requirements.txt`.

## 4. The skills
- [ ] `/docs-check` runs through the project's server and leaves no open defects.
- [ ] `/ui-check` passes afterwards.

## 5. Git hygiene & sign-off
- [ ] Specs, skill, defects and updates are separate commits; `git status` is clean.
- [ ] `specs/roadmap.md` marks Phase 11 as done.
- [ ] Reviewer confirms checks 1–4 passed, and the branch is merged.
