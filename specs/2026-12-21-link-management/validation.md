# Phases 4–6 — Link management UI, mobile polish & docs: Validation

This phase is done and can be merged into `main` when **every** check below passes.

## 1. Lint, build & backend tests
```bash
cd frontend && npm run lint && npm run build
cd backend && source .venv/bin/activate && pytest -q
```
- [ ] Lint reports no errors or warnings, and the build succeeds.
- [ ] `pytest` passes. The backend is unchanged, so this is a regression check.

## 2. End-to-end, two users (phone width, 375px)
Run the backend and `npm run dev`. For **each** of two new emails (user A, then user B):

**Add**
- [ ] "Add link" opens the form at the top of the list. Cancel closes it.
- [ ] Saving with an empty URL shows "URL is required." and sends no request.
- [ ] `ftp://example.com` shows the http/https error. A title of 256 characters shows the length error.
- [ ] Saving `https://Example.com` with a title and notes adds it to the top of the list as `https://example.com/` with a yellow `Pending` badge.
- [ ] A second link without a title shows its URL as the heading, and it is listed first (newest first).
- [ ] Adding `https://example.com/` again shows "You have already saved this URL" in the form, and the form keeps the input.
- [ ] While saving, the button reads "Saving…" and is disabled.

**Edit**
- [ ] Edit opens the form pre-filled in place of the card.
- [ ] Changing the title and notes and saving updates the card.
- [ ] Clearing a title (whitespace only) makes the card show the URL as its heading.
- [ ] Changing the URL to another of the user's URLs shows the `409` message in the card.
- [ ] Cancel restores the card unchanged.
- [ ] A reload shows the edits persisted.

**Delete**
- [ ] Delete asks "Delete this link?". Cancel keeps the link.
- [ ] Confirming shows "Deleting…" and removes the card. A reload confirms it is gone.

**Isolation**
- [ ] User B starts with "No links yet" even though user A has links, and B can save the same URLs as A.
- [ ] Logging back in as A shows only A's links.

## 3. Layout
- [ ] No horizontal scroll at 375px, 768px and 1280px, on the list, the open add form, the edit form and the delete confirmation.
- [ ] Buttons are at least 40px tall, and action rows wrap instead of overflowing.
- [ ] No errors in the browser console.

## 4. Fresh clone (Phase 6)
- [ ] `git clone` of the branch into an empty folder, followed by **only** the README steps:
  - creates the databases
  - installs the backend
  - runs `alembic upgrade head` and `pytest`
  - starts the API
  - installs, lints, builds and starts the frontend
  - signs in and saves a link
- [ ] `backend/.env.example` lists every setting in `app/config.py`, and `frontend/.env.example` lists `VITE_API_BASE_URL`.

## 5. Rules & scope
- [ ] `grep -rn "fetch(" frontend/src` matches only `frontend/src/services/api.js`.
- [ ] The runtime dependencies are still only `react`, `react-dom`, `react-router` and `zustand`.
- [ ] No backend changes: `git diff --stat main...HEAD -- backend` is empty.

## 6. Git hygiene
- [ ] `specs/roadmap.md` marks Phases 4–6 as done.
- [ ] `git status` is clean on `feature/phase-4-6-link-management`.
- [ ] `git diff --stat main...HEAD` touches only `frontend/`, `specs/2026-12-21-link-management/`, `specs/roadmap.md`, `specs/tech-stack.md` and `README.md`.

## 7. Sign-off
- [ ] Reviewer confirms checks 1–6 passed.
- [ ] Merged into `main`. The MVP is complete, and the next phase is Phase 7, RAG ingestion.
