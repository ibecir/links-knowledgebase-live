# Phase 12 — Google Sheet report from Claude Code: Validation

This phase is done and can be merged when **every** check below passes.

## 1. Server
- [ ] `claude mcp list` shows `n8n-mcp` as connected.
- [x] No token in the repo: `.mcp.json` only names `N8N_MCP_TOKEN`, and `.claude/settings.local.json` is ignored by git.

## 2. The command
- [ ] `/sheet-report <sheet url>` writes `health`, `detail` and `checked_at` next to each link, and reports the counts and the broken rows.
- [ ] With a tab name, it checks that tab.
- [ ] A wrong URL, an unknown tab and a sheet without a link column each give the workflow's message.
- [ ] Without a URL it asks for one.
- [ ] Every run ends as *Success* in n8n; none is left *Waiting*.

## 3. The form
- [x] The form in the browser still shows "The sheet is updated" with the counts, and "Nothing was checked" with the reason.

## 4. Rules & scope
- [x] The workflow in n8n matches the file in the repo.
- [x] `/docs-check` leaves no open defects.
- [x] No changes in `backend/` or `frontend/`.

## 5. Git hygiene & sign-off
- [x] Specs and implementation are separate commits; `git status` is clean.
- [ ] `specs/roadmap.md` marks Phase 12 as done.
- [ ] Reviewer confirms checks 1–4 passed, and the branch is merged.

## Results so far (2026-12-23)
- **Tested in a temporary n8n 3.7.4, with the Google nodes replaced by fixed data:** the command's MCP calls for a working sheet, a tab name, an unknown tab and an unpublished workflow, and both last pages of the form. A sheet that cannot be opened was tested in `manual` mode. Every MCP run ended as *Success*.
- **`/docs-check`:** the MCP setup, the command's settings and the n8n nodes match the current docs. Tests, lint and build pass.
- **Still open:** sections 1 and 2 on the real n8n and a real sheet. They need the access token and the published workflow.
