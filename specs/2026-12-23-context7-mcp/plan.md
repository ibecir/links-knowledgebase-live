# Phase 11 — Library docs with Context7 MCP: Plan

Work on branch `feature/phase-11-context7-mcp`. See [`requirements.md`](requirements.md) for scope, findings and decisions. If the implementation has to differ from the specs, change the spec first.

## 1. Specs
1.1 Update `roadmap.md` and `tech-stack.md`, and write this folder.
1.2 Commit: `Phase 11: specs for Context7 MCP`.

## 2. Server and skill
2.1 `context7` in `.mcp.json`; the key in `.claude/settings.local.json`, which git ignores.
2.2 `.claude/skills/docs-check/SKILL.md`.
2.3 The order implement → `/docs-check` → `/ui-check` in `CLAUDE.md`, and a reminder in the `ui-check` skill.
2.4 README section.
2.5 Commit: `Phase 11: Context7 MCP and docs-check skill`.

## 3. Findings of the first check
3.1 Defects A1–A4, each with a test. Commit.
3.2 Updates B1–B9. Commit.

## 4. Validation
4.1 Run `/docs-check`, then `/ui-check`.
4.2 Run every check in [`validation.md`](validation.md) and record the results there.
4.3 Mark Phase 11 done in `specs/roadmap.md` and commit.
