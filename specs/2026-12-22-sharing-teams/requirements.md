# Phase 7 — Teams & link sharing: Requirements

## Context
- **Roadmap phase:** Phase 7 (see [`../roadmap.md`](../roadmap.md)). New phase; RAG ingestion, Ask your links and MCP move to Phases 8–10. Older phase folders keep the numbers they were written with.
- **Branch:** `feature/phase-7-sharing-teams` (from `main` @ `2677ef8`, which has Phases 4–6 merged).
- **Governing specs:** [`../mission.md`](../mission.md), [`../tech-stack.md`](../tech-stack.md).

Until now a link was visible only to its owner, and teams and sharing were a non-goal. This phase makes them part of the product, so the mission, tech stack and `CLAUDE.md` change with it.

## Goal
A signed-in user can create teams, share any of their links with several people and several teams, and choose for each whether they can view or edit. Recipients find those links under "Shared with me".

## Scope

### In scope
**Teams**
- Create, list, rename and delete teams. A user sees every team they belong to, with its members.
- The owner adds members by email and removes them. A member can leave.

**Sharing**
- A link's owner shares it with a user (by email) or with a team they belong to, as `view` or `edit`.
- The owner lists a link's shares, changes a permission, and stops sharing.
- Recipients list the links shared with them, with the owner's email, their effective permission, and how it reached them (directly, and/or which teams).
- Recipients can get a link, and update its url, title and description with `edit`.

**Frontend**
- "Links" and "Teams" navigation; "My links" and "Shared with me" tabs.
- A Share button on the user's own cards. Shared cards show who shared them, through what, and the permission.
- A Teams page for everything under **Teams** above.
- Every form and confirmation opens in a modal, including the existing add, edit and delete link actions.

### Out of scope
- Email notifications, invitations to accept or decline, public links.
- Transferring team ownership, extra roles, nested teams.
- Re-sharing by recipients, or hiding a link that was shared with you.
- A share count on link cards; the share modal shows the shares.
- A frontend test framework (as in Phase 3, D3).

## API contract
Bodies reject unknown fields (`422`). Status codes for each role are in the access rules of [`../tech-stack.md`](../tech-stack.md).

| Endpoint | Body | Response |
|----------|------|----------|
| `GET /api/teams` | | `[Team]`, sorted by name |
| `POST /api/teams`, `PATCH /api/teams/{id}` | `{name}` | `Team`; `409` if the user already has a team with this name |
| `POST /api/teams/{id}/members` | `{email}` | `Team`; `409` if already a member |
| `GET /api/links/shared` | | `[SharedLink]`, newest link first |
| `GET /api/links/{id}/shares` | | `[Share]`, oldest first |
| `POST /api/links/{id}/shares` | `{email}` **or** `{team_id}`, optional `permission` (default `view`) | `Share`; `400` for the owner's own email, `404` for a team they are not in, `409` if already shared, `422` for both or neither target |
| `PATCH /api/links/{id}/shares/{share_id}` | `{permission}` | `Share` |

- `Team`: `id`, `name`, `owner_id`, `members: [{id, email}]` (including the owner, sorted by email), `created_at`.
- `Share`: `id`, `permission`, `user: {id, email} | null`, `team: {id, name} | null`, `created_at`.
- `SharedLink`: the link's fields plus `owner_email`, `permission`, `shared_directly`, `teams: [name]`.
- The link response from Phase 2 is unchanged.

## Decisions
| # | Decision | Rationale |
|---|----------|-----------|
| D1 | The owner picks `view` or `edit` for each share | Your decision. |
| D2 | An unknown email creates the user, and no email is sent | Your decision. It matches the first-login behaviour. A mistyped email leaves an unused account. |
| D3 | The team owner manages the team; any member can share their own links with it and can leave | Your decision. |
| D4 | Shared links have their own tab | Your decision. "My links" keeps its meaning and its API. |
| D5 | Only the link's owner can delete it, share it, or see its shares | "Can edit" is about the content, and access stays under one person's control. |
| D6 | A link that reaches a user several ways is listed once, with the strongest permission | Adding a share never takes access away. |
| D7 | Leaving or being removed from a team also ends that person's shares with it | Otherwise the team would keep links whose owner can no longer see the team. The links and direct shares stay. |
| D8 | No access is `404`; visible but not allowed is `403` | `404` does not reveal that a link exists. Someone who can already see it gets a clear reason. |
| D9 | The team owner is also stored as a member, and cannot leave | Access checks need one rule. A team always has an owner. |
| D10 | One `link_shares` table with a user **or** a team target, enforced by a check constraint | One place for permissions, and the database rejects invalid rows. |
| D11 | An editor's url change is still checked against the **owner's** list, with its own `409` message | The unique constraint belongs to the owner. "You have already saved this URL" would be wrong for an editor. |
| D12 | Members can see each other's emails | Email is the only identity in the app. |
| D13 | Forms and confirmations open in modals, replacing the inline forms (also D2 and D6 of Phases 4–6) | Your decision after reviewing the first version. Lists stay calm and the action gets full focus. |
| D14 | Modals use the native `<dialog>` element | Focus handling, Esc and the backdrop come with the browser, so no dependency is needed. |
