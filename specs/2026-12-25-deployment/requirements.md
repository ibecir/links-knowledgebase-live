# Phase 16 — Deployment: Requirements

## Context
- **Roadmap phase:** Phase 16 (see [`../roadmap.md`](../roadmap.md)). It was planned as "Deploy the MCP server"; it now deploys the app itself, and the MCP server moves to Phase 17.
- **Branch:** `feature/phase-16-deployment` (from `main`).
- **Governing specs:** [`../mission.md`](../mission.md), [`../tech-stack.md`](../tech-stack.md).

## Goal
The app runs online with the data from the local database, and every merge to `main` redeploys it.

## Scope

### In scope
- A script that copies the local database to DigitalOcean Managed PostgreSQL. The user runs it.
- OpenRouter free models instead of Ollama, locally and in production.
- Terraform that creates the backend and the frontend on Render's free plan. The user runs it.
- A GitHub Actions workflow that redeploys both after every merge.
- Closing the DNS gap in page fetching, listed under "Known limits" of Phases 14–15.
- Step-by-step instructions in the README.

### Out of scope
- The public MCP server and the `ask_knowledge_base` tool (Phase 17). `/mcp` accepts only localhost until then.
- n8n in production: no share emails and no daily link checks on the live app.
- Creating the database cluster with Terraform, custom domains, staging, and running tests in GitHub Actions.

## Decisions
| # | Decision | Rationale |
|---|----------|-----------|
| D1 | The same OpenRouter models locally and in production | Vectors of different models cannot be compared. This way copied data works as it is |
| D2 | `nvidia/nemotron-3.5-embed-1b:free`, all 2048 dimensions | Free and made for search. Exact search needs no index, so the size is not a problem |
| D3 | `google/gemma-4-31b-it:free`, then `nvidia/nemotron-3.5-lightning:free` | Free models are often busy. Only `:free` models are listed, so a fallback is never billed |
| D4 | Plain HTTP calls with `httpx2` | Two simple requests; no new dependency, and `ollama` is removed |
| D5 | The migration deletes the old vectors | They cannot be converted. The pages are read again with the Ingest button |
| D6 | The script replaces the whole database, after the user types its name | Simple and repeatable; no merging of two databases |
| D7 | Terraform runs on the user's machine, with local state | Requested. No remote state |
| D8 | Terraform creates the backend and then ignores it (`ignore_changes = all`) | The Render provider cannot update free web services ([#80](https://github.com/render-oss/terraform-provider-render/issues/80)). Settings are changed in the Render dashboard |
| D9 | GitHub Actions deploys through Render's API; Render's auto-deploy is off | Requested. The first version used deploy hooks, which cannot set secrets or report a failed deploy |
| D10 | Migrations run in the backend's start command | Render's free plan has no pre-deploy command. One instance, so they never run twice at once |
| D11 | Page requests go to the address that was checked | A hostile DNS server could answer differently the second time |
| D12 | The copy script refuses the local server as its target | Pasting the wrong URL must never delete the source |
| D13 | The copy script reads both connection strings from `backend/.env` | Requested. The app ignores the DigitalOcean one |
| D14 | The live app's secrets are managed in GitHub Actions and copied to Render on every deploy | Requested. The backend needs them in its environment to run, so Render has a copy |

## Known limits
- **Free embedding models:** OpenRouter has only two, both from NVIDIA, and both were down on 2026-12-25. While they are down, ingesting and questions answer `503`; the rest of the app works.
- **Free plans:** the backend sleeps after 15 minutes without traffic, and waking takes about a minute. OpenRouter allows 20 requests a minute and 50 a day, or 1000 a day after buying 10 credits.
- **Privacy:** pages' text and questions go to OpenRouter and the model's provider, which may log them or train on them.
- **Login needs only an email**, and the app is now public. Anyone who knows a user's email can sign in as them. Accepted in `mission.md`.
- In some Render workspaces the provider fails after creating a web service ([#126](https://github.com/render-oss/terraform-provider-render/issues/126)). The README has the way around it.
