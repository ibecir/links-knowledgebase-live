# Phase 3 — Frontend foundation, login & links list: Requirements

## Context
- **Roadmap phase:** Phase 3 — Frontend foundation, login & links list (see [`../roadmap.md`](../roadmap.md)).
- **Branch:** `feature/phase-3-frontend-foundation` (from `main` @ `d73a395`, which has Phase 2 merged).
- **Governing specs:** [`../mission.md`](../mission.md), [`../tech-stack.md`](../tech-stack.md).

Phases 1–2 delivered email-only JWT auth (`POST /api/auth/login`, `GET /api/auth/me`) and full links CRUD under `/api/links`. Until now `frontend/` held only placeholder folders. This phase adds the first usable UI on top of that API. Phase 4 adds the create/edit form and Phase 5 adds delete; both reuse the `api.js` functions, the store and the components built here.

## Goal
A user opens the app, signs in with just an email, stays signed in across reloads and sees **their own** links, newest first, each with a status badge. Logging out, or a rejected token, returns them to the login page. The UI uses the warm Google palette and works at phone width.

## Scope

### In scope
**Bootstrap**
- Vite + React (JavaScript/JSX) app in `frontend/`, scaffolded from the official `react` template. Demo assets and CSS are removed.
- Runtime dependencies: `react`, `react-dom`, `react-router`, `zustand`. No UI framework.
- `.env.example` with `VITE_API_BASE_URL=http://localhost:8000/api`.
- `src/index.css`: the palette variables from `tech-stack.md`, a system font stack, and mobile-first styles for the layout, cards, inputs, buttons, errors, spinner and badges.
- `components/Layout.jsx`: a header with the app name and, when signed in, the user's email and a Log out button, plus a centered container (max width 720px).

**Auth**
- `services/api.js`, a single `request()` wrapper that:
  - prefixes `VITE_API_BASE_URL`
  - adds `Authorization: Bearer <token>` from the store
  - sends and parses JSON, and returns `null` for a `204`
  - throws an `Error` with a readable message taken from `detail`, whether that is a string or FastAPI's 422 list
  - throws "Cannot reach the server" on a network failure
  - on a `401` for a request that sent a token, calls `logout()`
- `api.js` exports `login`, `getMe`, `getLinks`, `getLink`, `createLink`, `updateLink` (PATCH) and `deleteLink`. The last four are for Phases 4–5.
- `context/authStore.js`: a Zustand store holding `user`, `token`, `login(email)` and `logout()`, persisted to `localStorage` under the key `link-manager-auth`.
- `pages/LoginPage.jsx`: an email field, a submit button that shows a loading state (and is disabled while empty or loading), and the server's error message on failure.
- Routing (`App.jsx`):
  - `/login` is public-only: a signed-in user is sent to `/`.
  - `/` (the links page) is protected: a visitor with no token is sent to `/login`.
  - Any other path redirects to `/`.

**Links list**
- `hooks/useLinks.js` returns `{ links, loading, error, reload }`.
- `pages/LinksPage.jsx` has a loading state (spinner), an error state (message + Retry), an empty state ("No links yet") and the list.
- `components/LinkCard.jsx` shows:
  - the title, or the URL as the heading when there's no title, so the URL appears only once
  - the URL as a link that opens in a new tab (`rel="noopener noreferrer"`)
  - the description
  - a `StatusBadge`
  - the date the link was saved
- `components/StatusBadge.jsx`: a pill colored by status. `pending` is yellow with dark text, `processing` blue, `ingested` green and `failed` red.
- `components/Spinner.jsx`, `components/ErrorMessage.jsx`.

### Out of scope
- The create/edit form (Phase 4), delete (Phase 5).
- Any backend change. CORS already allows `http://localhost:5173`.
- A frontend test framework. Verification is lint, build and a manual checklist (D3).
- Pagination, search, sorting or filtering of links.

## Decisions
| # | Decision | Rationale |
|---|----------|-----------|
| D1 | Use the `react-router` package (v8), declarative mode (`BrowserRouter` + `Routes`) | v8 removed the `react-router-dom` re-export. Declarative mode is the smallest setup for two routes. |
| D2 | The protected and public-only routes read `token` from the store. `logout()` and the 401 handler only clear the store, and the routes redirect by themselves | One source of truth. `api.js` needs no access to the router. |
| D3 | No test framework; verify with `npm run lint`, `npm run build` and the manual checklist | Your decision for this phase. It avoids extra dependencies for a thin UI. |
| D4 | Lint with **oxlint**, which the current Vite React template ships | Default tooling; no extra config. |
| D5 | Only the token is checked on the client, and its expiry is not decoded | The API is the authority. An expired token gets a `401`, which logs the user out (tech-stack: "logs out on 401"). |
| D6 | The 401 handler logs out only when the request sent a token | A failed login (`422`) must never clear a session. |
| D7 | The login form uses `noValidate` and shows the server's validation message | One validation source (the backend's `EmailStr`), and the error state is always visible. |
| D8 | `updateLink` uses `PATCH` | Phase 4's edit form sends only the fields it changes. |
| D9 | `useLinks` fetches inside the effect with an `ignore` flag, and `reload` bumps an attempt counter | No state is set synchronously in the effect (oxlint `set-state-in-effect`), and a late response can't overwrite a newer one. |
| D10 | Identical GETs already in flight share one request (`api.js`, keyed by token + path) | React StrictMode runs effects twice in development, which made the links page send `GET /api/links` twice. StrictMode stays on for its checks, and a finished request is never cached, so later reloads still fetch fresh data. |
