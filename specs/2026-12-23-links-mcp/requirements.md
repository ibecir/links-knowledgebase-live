# Phase 13 — Links MCP server: Requirements

## Context
- **Roadmap phase:** Phase 13 (see [`../roadmap.md`](../roadmap.md)). It brings the links part of the old "MCP tool" phase forward. RAG ingestion and Ask your links move to Phases 14–15; deploying the server becomes Phase 16.
- **Branch:** `feature/phase-13-links-mcp` (from `feature/phase-12-n8n-mcp`, which is not merged yet).
- **Governing specs:** [`../mission.md`](../mission.md), [`../tech-stack.md`](../tech-stack.md).

## Goal
An AI assistant can create, read, update and delete a user's links through our own MCP server. It runs locally now, and deploying it later needs configuration, not a rewrite.

## Scope

### In scope
- An MCP server at `/mcp` in the backend, with four tools: `create_link`, `read_links`, `update_link`, `delete_link`.
- Sign-in with the app's JWT.
- The server in `.mcp.json`, and instructions for getting a token.

### Out of scope
- Deploying it (Phase 16).
- OAuth, or a separate kind of token.
- Tools for sharing, teams or the knowledge base.
- Changes to the frontend or the database.

## Behaviour
- The tools follow the app's access rules. Read: own and shared links. Update: own links and "can edit" shares. Delete: own links only.
- Each link read says how the user can use it (`access`) and whose it is (`owner_email`).
- In `update_link`, omitted fields stay as they are, and an empty title or description is cleared.
- `delete_link` is marked as destructive and `read_links` as read-only, so clients know when to ask first.

## Decisions
| # | Decision | Rationale |
|---|----------|-----------|
| D1 | Inside the backend, not a separate program | One process, one configuration and one set of rules; deploying the backend deploys the MCP server |
| D2 | Streamable HTTP, not stdio | Others can connect to it later without installing anything |
| D3 | The login JWT is the only authentication | No OAuth in this project. The token lasts 7 days, then it has to be replaced |
| D4 | Stateless | Any number of workers can serve it |
| D5 | One tool for one link or all of them | Four tools, one for each CRUD action |
| D6 | `MCP_PUBLIC_HOST` is empty by default | Only localhost is accepted until someone chooses to deploy |

## Known risk for deployment
Login needs only an email, so anyone who knows a user's email can get a token for them. The mission accepts this. On a public server it is easier to exploit, so Phase 16 starts by deciding whether access must be limited.
