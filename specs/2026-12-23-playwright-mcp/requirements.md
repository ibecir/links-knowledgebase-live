# Phase 10 — UI checks with Playwright MCP: Requirements

## Context
- **Roadmap phase:** Phase 10 (see [`../roadmap.md`](../roadmap.md)). New phase, followed by Context7 MCP (Phase 11); RAG ingestion, Ask your links and MCP tool move to Phases 12–14.
- **Branch:** `feature/phase-10-playwright-mcp` (from `feature/phase-9-share-notifications`, whose pull request is still open).
- **Governing specs:** [`../mission.md`](../mission.md), [`../tech-stack.md`](../tech-stack.md).

Until now each phase was checked in a browser by hand, so a new feature could break an older screen or the phone layout unnoticed.

## Goal
After every new feature, Claude uses the app in a real browser and reports whether it still works and fits phones.

## Scope

### In scope
- Playwright MCP in a project `.mcp.json`.
- The `/ui-check` skill: starts a separate copy of the app, runs the check, stops the copy, and reports.
- The workflow rule in `CLAUDE.md`.
- The first check, with fixes for small, clear defects it finds.

### Out of scope
- Context7 MCP (Phase 11).
- Written Playwright tests, a frontend test framework, or CI.
- Checking n8n workflows and emails.
- Redesigns. Findings that need a design decision are reported, not changed.

## What the check covers
| Area | Checks |
|------|--------|
| Existing features | Sign in and out, links, teams, sharing and permissions, the share email's `/open` link, the Broken badge |
| Mobile and layout | Every page and modal at 375, 768 and 1280px |
| Health | Console errors and failed requests |
| New feature | The UI checks in the current phase's `validation.md` |

## Decisions
| # | Decision | Rationale |
|---|----------|-----------|
| D1 | A workflow rule plus a skill starts the check, with no hook | Your decision. It runs once per finished feature and does not interrupt small edits. |
| D2 | The check uses a separate copy of the app and database | Your decision. It creates, shares and deletes data, and sharing in the dev app would send real emails. |
| D3 | Playwright and Context7 are separate phases | Your decision to add Context7 later. Phase 10 can be finished without it. |
| D4 | Installed Google Chrome, headless, with a clean session each time | No browser download, no window in the way, and nothing left over from an earlier check. |
| D5 | The server version is pinned | A check should not change because a tool was updated. |
| D6 | The browser may only request the copy's addresses | Guards against opening the real app by mistake. It is not a security boundary. |
| D7 | The check runs on a production build of the frontend | Vite allows one dev server per project, and yours may be running. It is also what users would get. |
