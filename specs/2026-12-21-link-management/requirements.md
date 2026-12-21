# Phases 4–6 — Link management UI, mobile polish & docs: Requirements

## Context
- **Roadmap phases:** Phase 4 (Add & edit link), Phase 5 (Delete & mobile polish) and Phase 6 (Integration & docs), delivered together as **one phase**, as you requested (see [`../roadmap.md`](../roadmap.md)).
- **Branch:** `feature/phase-4-6-link-management` (from `main` @ `de749cb`, which has Phase 3 merged).
- **Governing specs:** [`../mission.md`](../mission.md), [`../tech-stack.md`](../tech-stack.md).

Phase 3 delivered the frontend shell, email login and the read-only links list, plus `createLink`, `updateLink` and `deleteLink` in `api.js`, ready for this phase. This phase finishes the MVP: full link CRUD from the UI on any screen size, and a README that takes a fresh clone to a running app.

## Goal
A signed-in user can add, edit and delete their links from the UI, on a phone as well as on a desktop, with clear validation and server errors. Someone with only the repository and the README can set up and run the whole app.

## Scope

### In scope
**Add & edit (Phase 4)**
- `components/LinkForm.jsx`, one form used for both create and edit:
  - fields: `url` (required), `title` (optional), `description`, labelled "Notes" (optional)
  - inline validation before submit:
    - the URL is required and must parse as an `http:`/`https:` URL
    - the title is at most 255 characters
    - notes are at most 2000 characters
  - the server's error message (e.g. `409 You have already saved this URL`, or a `422`) shows inside the form
  - a "Saving…" state with disabled buttons, and a Cancel button
- An "Add link" button on the links page opens the form at the top of the list. A new link is added to the top of the list.
- An "Edit" button on a card turns that card into the form, pre-filled. Saving replaces the card in the list.

**Delete & mobile polish (Phase 5)**
- A "Delete" button on each card asks for confirmation inside the card ("Delete this link?" with Cancel and Delete), then shows a "Deleting…" state. On success the card is removed; on failure the error shows in the card.
- Buttons are at least 40px tall (tap targets). Button rows wrap on narrow screens.
- The layout is checked at 375px (phone), 768px (tablet) and 1280px (desktop) widths, with no horizontal scroll at any of them.

**Integration & docs (Phase 6)**
- An end-to-end check with two different emails, doing full CRUD as each user.
- The root `README.md` covers prerequisites, databases, backend, frontend, checks, a configuration table and troubleshooting.
- Both `.env.example` files are confirmed to match `config.py` and `api.js`.
- A fresh clone of the branch is set up by following only the README.

### Out of scope
- Backend changes. The Phase 2 API already covers everything.
- Changing `status`, retry and RAG work (Phase 7+).
- Search, sorting, pagination, tags, undo.
- A frontend test framework (as in Phase 3, D3).

## Decisions
| # | Decision | Rationale |
|---|----------|-----------|
| D1 | Phases 4, 5 and 6 are delivered as one phase and one branch | Your request. The roadmap keeps the numbers 4–6 under one heading, so the future phase numbers (7–9) are unchanged. |
| D2 | The add form and the edit form are **inline** (top of the list, and in place of the card), with no new routes | Fewer moving parts, the user keeps their place in the list, and it works well on phones. |
| D3 | After a create, update or delete, the list is updated **locally** from the API's response, with no refetch | One request per action. The response is the saved link, so the card shows the server's normalized URL and trimmed fields. |
| D4 | The edit form sends `PATCH` with all three fields | Clearing a title sends `""`, which the API stores as `null` (Phase 2, D9). PATCH matches `api.updateLink` from Phase 3. |
| D5 | Client-side validation mirrors the server's rules, and the server stays the authority | Instant feedback for common mistakes. Anything else (duplicates, edge cases) still shows the server's message. |
| D6 | Delete is confirmed inside the card rather than with `window.confirm` | It matches the palette, is easy to tap on phones, and can show a loading state and an error. |
| D7 | The mutation actions live in `useLinks`, and the components only call them and show errors | One place owns the list state, with no new state library (tech-stack rule). |
