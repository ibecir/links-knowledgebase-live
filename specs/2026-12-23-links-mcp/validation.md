# Phase 13 — Links MCP server: Validation

This phase is done and can be merged when **every** check below passes.

## 1. Automated tests
- [ ] `pytest` passes, including the tests from earlier phases.
- [ ] The server lists exactly four tools, and each one works over HTTP.
- [ ] A missing, invalid or expired token gets `401`.
- [ ] Owner, "can edit", "can view" and no access behave as in the API.
- [ ] A duplicate or invalid URL gives a readable message; an unexpected error reveals nothing internal.
- [ ] Unknown API paths still return a JSON `404`.

## 2. In Claude Code
- [ ] `claude mcp list` shows `link-manager` as connected.
- [ ] As a test user, one link is created, read, updated and deleted, and the app shows each change.

## 3. Ready to deploy
- [ ] With two workers and `MCP_PUBLIC_HOST` set, requests for that host work and requests for another host are refused.
- [ ] No OAuth metadata is published.

## 4. Rules & scope
- [ ] No token in the repo.
- [ ] No changes in `frontend/` and no migration.
- [ ] `/docs-check` and then `/ui-check` pass.

## 5. Git hygiene & sign-off
- [ ] Specs and implementation are separate commits; `git status` is clean.
- [ ] `specs/roadmap.md` marks Phase 13 as done.
- [ ] Reviewer confirms checks 1–4 passed, and the branch is merged.
