# Phase 13 — Links MCP server: Validation

This phase is done and can be merged when **every** check below passes.

## 1. Automated tests
- [x] `pytest` passes, including the tests from earlier phases.
- [x] The server lists exactly four tools, and each one works over HTTP.
- [x] A missing, invalid or expired token gets `401`.
- [x] Owner, "can edit", "can view" and no access behave as in the API.
- [x] A duplicate or invalid URL gives a readable message; an unexpected error reveals nothing internal.
- [x] Unknown API paths still return a JSON `404`.

## 2. In Claude Code
- [ ] `claude mcp list` shows `link-manager` as connected.
- [ ] As a test user, one link is created, read, updated and deleted, and the app shows each change.

## 3. Ready to deploy
- [x] With two workers and `MCP_PUBLIC_HOST` set, requests for that host work and requests for another host are refused.
- [x] No OAuth metadata is published.

## 4. Rules & scope
- [x] No token in the repo.
- [x] No changes in `frontend/` and no migration.
- [x] `/docs-check` and then `/ui-check` pass.

## 5. Git hygiene & sign-off
- [x] Specs and implementation are separate commits; `git status` is clean.
- [ ] `specs/roadmap.md` marks Phase 13 as done.
- [ ] Reviewer confirms checks 1–4 passed, and the branch is merged.

## Results so far (2026-12-23)
- **`pytest`:** 184 passed. The MCP tests use `/mcp` over HTTP, as a client does.
- **SDK client:** the official MCP client listed the four tools, and created, updated, read and deleted a link on a temporary copy of the app.
- **Deployment rehearsal:** two workers with `MCP_PUBLIC_HOST=links.example.com`: 20 of 20 requests for that host answered, 20 of 20 for another host refused with `421`.
- **`/docs-check`:** no findings for the MCP SDK, FastAPI, Starlette and Pydantic. Context7 has no docs for the installed FastAPI and Starlette versions, so those were checked against the current ones. Lint and build pass.
- **`/ui-check`:** every item passed at 375, 768 and 1280px. A link created through MCP shows in the app.
- **Still open:** section 2, in Claude Code itself. It needs a token and a restart.
