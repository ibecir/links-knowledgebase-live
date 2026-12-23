# Phase 12 — Google Sheet report from Claude Code: Plan

Work on branch `feature/phase-12-n8n-mcp`. See [`requirements.md`](requirements.md) for scope and decisions. If the implementation has to differ from the specs, change the spec first.

## 1. Specs
1.1 Update `roadmap.md` and `tech-stack.md`, and write this folder.
1.2 Commit: `Phase 12: replan and specs for n8n MCP`.

## 2. Workflow
2.1 *In a browser?* and one last page in `n8n/workflows/google-sheet-report.json`, with MCP access switched on.
2.2 Import it into the local n8n, keeping its credentials.

## 3. Server and command
3.1 `n8n-mcp` in `.mcp.json`.
3.2 `.claude/skills/sheet-report/SKILL.md`.
3.3 Setup in `n8n/README.md`, and a section in the root `README.md`.
3.4 Commit: `Phase 12: n8n MCP and sheet-report command`.

## 4. Validation
4.1 Run `/docs-check`. `/ui-check` is not needed: the app does not change.
4.2 Add the token, publish the workflow, and restart Claude Code.
4.3 Run every check in [`validation.md`](validation.md) and record the results there.
4.4 Mark Phase 12 done in `specs/roadmap.md` and commit.
