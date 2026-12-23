# Phase 10 — UI checks with Playwright MCP: Validation

This phase is done and can be merged when **every** check below passes.

## 1. Server
- [x] `claude mcp list` shows `playwright` as connected.
- [x] `.mcp.json` pins the version and contains no secrets.

## 2. The copy of the app
- [x] `servers.sh start` creates and migrates `linkknoledgebase_uicheck`, and both `8001` and `5174` answer.
- [x] `servers.sh stop` frees both ports and drops the database. The apps on `8000` and `5173` keep running.
- [x] After a failed start, nothing is left running.
- [x] The number of rows in `linkknoledgebase` is the same before and after a check, and no share email is sent.

## 3. First check
- [x] Existing features: every item in `SKILL.md` passes.
- [x] Every page and modal fits at 375, 768 and 1280px.
- [x] No unexpected console errors or failed requests.

## 4. Rules & scope
- [x] `pytest -q`, `npm run lint` and `npm run build` pass.
- [x] No new dependencies in `package.json` or `requirements.txt`.

## 5. Git hygiene & sign-off
- [x] Specs, implementation and fixes are separate commits; no screenshots are committed; `git status` is clean.
- [x] `specs/roadmap.md` marks Phase 10 as done.
- [ ] Reviewer confirms checks 1–4 passed, and the branch is merged. The next phase is Phase 11, Context7 MCP.

## Result of the first check (2026-12-23)
- **Existing features:** every item passed at 375px.
- **Layout:** every page and modal in `SKILL.md`, plus the edit link and leave team modals, passed at 375, 768 and 1280px, with a long title, URL and email.
- **Found and fixed:** from 640px up, the last card touched the bottom edge of the page, because the wider `.container` rule removed the bottom padding of `.main` (`frontend/src/index.css`). The whole check was repeated after the fix.
- **Console and requests:** only refusals caused on purpose: `422` for an invalid email, `409` for a duplicate URL, and one `401` for a session from before the test database was recreated.
- **Your data:** the same number of rows before and after, and share emails were off in the copy.
