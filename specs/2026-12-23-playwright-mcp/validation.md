# Phase 10 — UI checks with Playwright MCP: Validation

This phase is done and can be merged when **every** check below passes.

## 1. Server
- [ ] `claude mcp list` shows `playwright` as connected.
- [ ] `.mcp.json` pins the version and contains no secrets.

## 2. The copy of the app
- [ ] `servers.sh start` creates and migrates `linkknoledgebase_uicheck`, and both `8001` and `5174` answer.
- [ ] `servers.sh stop` frees both ports and drops the database. The apps on `8000` and `5173` keep running.
- [ ] After a failed start, nothing is left running.
- [ ] The number of rows in `linkknoledgebase` is the same before and after a check, and no share email is sent.

## 3. First check
- [ ] Existing features: every item in `SKILL.md` passes.
- [ ] Every page and modal fits at 375, 768 and 1280px.
- [ ] No unexpected console errors or failed requests.

## 4. Rules & scope
- [ ] `pytest -q`, `npm run lint` and `npm run build` pass.
- [ ] No new dependencies in `package.json` or `requirements.txt`.

## 5. Git hygiene & sign-off
- [ ] Specs, implementation and fixes are separate commits; no screenshots are committed; `git status` is clean.
- [ ] `specs/roadmap.md` marks Phase 10 as done.
- [ ] Reviewer confirms checks 1–4 passed, and the branch is merged. The next phase is Phase 11, Context7 MCP.
