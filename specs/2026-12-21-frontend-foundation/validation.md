# Phase 3 — Frontend foundation, login & links list: Validation

Phase 3 is done and can be merged into `main` when **every** check below passes. Run the commands from `frontend/` unless noted.

## 1. Lint & build
```bash
npm install
npm run lint
npm run build
```
- [ ] `npm run lint` reports no errors or warnings.
- [ ] `npm run build` succeeds.

## 2. Manual end-to-end
Start the backend (`cd backend && uvicorn app.main:app --reload`) and the frontend (`npm run dev`), then open http://localhost:5173. Seed two links for user A with curl or `/docs`: one with a title and description, one with only a URL.

**Look & layout**
- [ ] Warm cream background, white cards, red primary button and brand.
- [ ] At 375px width: a single column, no horizontal scroll, long URLs wrap.
- [ ] At desktop width the content is centered (max 720px).

**Login**
- [ ] Opening `/` while logged out redirects to `/login`.
- [ ] An invalid email (`not-an-email`) shows the server's error message.
- [ ] The button shows "Signing in…" while the request runs.
- [ ] A new email signs in, opens `/` and shows the "No links yet" empty state.
- [ ] Visiting `/login` while signed in redirects to `/`.

**Links list**
- [ ] User A sees their links newest first, each with a yellow `Pending` badge (dark text) and the date saved.
- [ ] A link without a title shows its URL once, as the heading.
- [ ] Clicking a URL opens it in a new tab.
- [ ] While the list loads, a spinner shows.
- [ ] DevTools → Network shows exactly **one** `GET /api/links` after login and after a reload.

**Session**
- [ ] A reload keeps the session (`link-manager-auth` in localStorage).
- [ ] Log out clears the token and user and returns to `/login`.
- [ ] Logging in as user B shows none of user A's links.
- [ ] Setting the stored token to a garbage value and reloading logs the user out and shows `/login` (401 handling).
- [ ] With the backend unreachable, the list shows "Cannot reach the server" and a Retry button. Retry recovers once the backend is back.
- [ ] The browser console shows no unexpected errors.

## 3. Rules & scope
- [ ] `grep -rn "fetch(" src` matches only `src/services/api.js`.
- [ ] The runtime dependencies are only `react`, `react-dom`, `react-router` and `zustand`.
- [ ] No create, edit or delete UI, and no backend changes.
- [ ] `.env` is ignored by git, and `.env.example` is committed.

## 4. Git hygiene
- [ ] `specs/roadmap.md` marks Phase 3 as done.
- [ ] `git status` is clean on `feature/phase-3-frontend-foundation`.
- [ ] `git diff --stat main...HEAD` touches only `frontend/`, `specs/2026-12-21-frontend-foundation/`, `specs/roadmap.md`, `specs/tech-stack.md` and `README.md`.

## 5. Sign-off
- [ ] Reviewer confirms checks 1–4 passed.
- [ ] Merged into `main`. The next phase is Phase 4, Add & edit link.
