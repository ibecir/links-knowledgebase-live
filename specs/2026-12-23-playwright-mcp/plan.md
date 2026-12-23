# Phase 10 — UI checks with Playwright MCP: Plan

Work on branch `feature/phase-10-playwright-mcp`. See [`requirements.md`](requirements.md) for scope and decisions. If the implementation has to differ from the specs, change the spec first.

## 1. Specs
1.1 Update `roadmap.md`, `tech-stack.md` and `CLAUDE.md`, and write this folder.
1.2 Commit: `Phase 10: replan and specs for Playwright MCP`.

## 2. MCP server
2.1 `.mcp.json` with the pinned Playwright server.
2.2 `.gitignore`: `.playwright-mcp/`.

## 3. The skill (`.claude/skills/ui-check/`)
3.1 `servers.sh start|stop`: database, backend and frontend for the check.
3.2 `SKILL.md`: the steps, what to check, and the report.
3.3 A "UI check" section in the root `README.md`.
3.4 Commit: `Phase 10: Playwright MCP and ui-check skill`.

## 4. First check
4.1 Approve the server in Claude Code, restarting the session if needed.
4.2 Run `/ui-check` on the current app.
4.3 Fix small, clear defects, check again, and commit the fixes separately.

## 5. Validation
5.1 Run every check in [`validation.md`](validation.md) and record the result of the first check there.
5.2 Mark Phase 10 done in `specs/roadmap.md` and commit.
