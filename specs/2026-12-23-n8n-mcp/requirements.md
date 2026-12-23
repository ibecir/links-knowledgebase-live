# Phase 12 — Google Sheet report from Claude Code: Requirements

## Context
- **Roadmap phase:** Phase 12 (see [`../roadmap.md`](../roadmap.md)). New phase; RAG ingestion, Ask your links and MCP tool move to Phases 13–15.
- **Branch:** `feature/phase-12-n8n-mcp` (from `feature/phase-11-context7-mcp`, which is not merged yet).
- **Governing specs:** [`../mission.md`](../mission.md), [`../tech-stack.md`](../tech-stack.md).

`LM · Google Sheet report` (Phase 8) can only be started from its form in the browser. The local n8n now has its MCP server switched on.

## Goal
`/sheet-report <sheet url> [tab name]` in Claude Code checks the links in a Google Sheet and reports the result.

## Scope

### In scope
- The local n8n MCP server in `.mcp.json`, with the token kept out of the repo.
- The `/sheet-report` command, as a skill like the other two.
- A change to the workflow so that a run started through MCP finishes.
- Setup instructions.

### Out of scope
- Commands for the other workflows.
- Building or editing workflows through MCP.
- Changes to the app, or to how links are checked.

## How it works
1. The command starts the published workflow with `execute_workflow`, filling in the fields of its form.
2. n8n returns at once with an execution id. The command asks for the status with `get_workflow_execution` until the run ends.
3. It reads the message the form page would have shown, and the rows that are broken or unsure.

## The workflow change
The last page of a form puts a run on hold until a browser opens it. Through MCP nobody does, so the run would stay in *Waiting* forever. n8n sets `formMode` to `mcp` for these runs, so a new node, *In a browser?*, shows the last page only to people using the form. Both endings now pass through it, so the two last pages become one.

## Decisions
| # | Decision | Rationale |
|---|----------|-----------|
| D1 | `.mcp.json` names `N8N_MCP_TOKEN`; the value is in `.claude/settings.local.json` | Same as Context7: no secrets in the repo |
| D2 | Only the user can start the command (`disable-model-invocation`) | It writes to a sheet |
| D3 | It runs the published version (`production`) | A half-finished edit in the editor never touches a real sheet |
| D4 | It uses only `n8n-mcp` | A Claude account can have another n8n connected, with other workflows |
| D5 | One workflow for the form and the command | Two copies would drift apart |
