# Phase 12 — Google Sheet report from Claude Code: Validation

This phase is done and can be merged when **every** check below passes.

## 1. Server
- [ ] `claude mcp list` shows `n8n-mcp` as connected.
- [ ] No token in the repo: `.mcp.json` only names `N8N_MCP_TOKEN`, and `.claude/settings.local.json` is ignored by git.

## 2. The command
- [ ] `/sheet-report <sheet url>` writes `health`, `detail` and `checked_at` next to each link, and reports the counts and the broken rows.
- [ ] With a tab name, it checks that tab.
- [ ] A wrong URL, an unknown tab and a sheet without a link column each give the workflow's message.
- [ ] Without a URL it asks for one.
- [ ] Every run ends as *Success* in n8n; none is left *Waiting*.

## 3. The form
- [ ] The form in the browser still shows "The sheet is updated" with the counts, and "Nothing was checked" with the reason.

## 4. Rules & scope
- [ ] The workflow in n8n matches the file in the repo.
- [ ] `/docs-check` leaves no open defects.
- [ ] No changes in `backend/` or `frontend/`.

## 5. Git hygiene & sign-off
- [ ] Specs and implementation are separate commits; `git status` is clean.
- [ ] `specs/roadmap.md` marks Phase 12 as done.
- [ ] Reviewer confirms checks 1–4 passed, and the branch is merged.
