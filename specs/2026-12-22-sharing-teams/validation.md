# Phase 7 — Teams & link sharing: Validation

This phase is done and can be merged into `main` when **every** check below passes.

## 1. Database
Run against the test database.
- [ ] `alembic upgrade head`, `alembic downgrade -1` and `alembic upgrade head` succeed.
- [ ] `alembic check` finds no differences.
- [ ] The database rejects a share with both targets or with none.

## 2. Backend tests
`pytest -q` passes, and covers:

**Teams**
- [ ] Every new endpoint returns `401` without a token.
- [ ] Creating a team makes the creator its owner and first member. Blank and over-long names are `422`; a duplicate name for the same owner is `409`, and another owner can use it.
- [ ] Owner: rename, delete, add and remove members. Member: `403` for each. Non-member: `404` for each.
- [ ] Adding an existing member is `409`. A member can leave. The owner cannot (`400`).

**Sharing**
- [ ] One link can be shared with several users and several teams.
- [ ] `view`: get works; update is `403`. `edit`: get and update work. Both: delete and share management are `403`. Others: `404`.
- [ ] Any member can share their own link with the team; a non-member cannot (`404`).
- [ ] A link shared directly and through teams is listed once, with the strongest permission. The owner never sees their own link as shared.
- [ ] `GET /api/links` still returns only the user's own links.
- [ ] Access ends when a share is removed, a member is removed or leaves, or the team is deleted. A leaver's links stop being shared with the team.
- [ ] An unknown email creates a user who sees the link on first login. A refused request creates no user.
- [ ] Sharing twice with the same target is `409`; with yourself `400`; with both or neither target `422`.
- [ ] An editor changing the url to one the owner already has gets `409` with the editor's message.

## 3. Lint & build
- [ ] `npm run lint` and `npm run build` report no errors or warnings.

## 4. End-to-end in a browser
Run both apps against a temporary database. Users: A, B, C, and D who has never signed in.
- [ ] A creates a team and adds B. B sees the team without management controls.
- [ ] A shares one link with the team (can view), and another with C (can edit) and D.
- [ ] B sees the first link under "Shared with me", with A's email and the team's name, and has no Edit, Delete or Share button.
- [ ] C edits the second link, the card keeps its sharing details, and A sees the change after a reload.
- [ ] D signs in for the first time and sees the link.
- [ ] A changes a permission and stops sharing; the recipient sees both after a reload.
- [ ] B shares a link with the team, then leaves: B loses A's link and A loses B's.
- [ ] Errors (sharing with yourself, a duplicate share, a duplicate team name) show inside the modal, which stays open with the input kept.
- [ ] Every form and confirmation opens in a modal. Esc, Cancel and the close button close it without changes; clicking outside does not close it.
- [ ] Focus starts on the first field (or Cancel in a confirmation) and returns to the button that opened the modal.

## 5. Layout
- [ ] No horizontal scroll at 375, 768 and 1280px on My links, Shared with me and Teams, and with the share, add link and add member modals open.
- [ ] No unexpected errors in the browser console.

## 6. Rules & scope
- [ ] `grep -rn "fetch(" frontend/src` matches only `frontend/src/services/api.js`.
- [ ] No new runtime dependencies in `package.json` or `requirements.txt`.
- [ ] Every in-scope item in [`requirements.md`](requirements.md) is built, and nothing out of scope was added.

## 7. Git hygiene
- [ ] The specs and the implementation are separate commits.
- [ ] `specs/roadmap.md` marks Phase 7 as done, and `git status` is clean.

## 8. Sign-off
- [ ] Reviewer confirms checks 1–7 passed.
- [ ] Merged into `main`. The next phase is Phase 8, RAG ingestion.
