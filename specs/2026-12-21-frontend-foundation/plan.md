# Phase 3 — Frontend foundation, login & links list: Plan

Work on branch `feature/phase-3-frontend-foundation`. All paths are relative to `frontend/` unless noted otherwise. See [`requirements.md`](requirements.md) for scope and decisions.

## 1. Bootstrap
1.1 Scaffold the official Vite `react` template. Copy `package.json`, `index.html`, `vite.config.js`, `.oxlintrc.json`, `.gitignore`, `public/favicon.svg` and `src/main.jsx` into `frontend/`. Delete the `.gitkeep` placeholders and the demo assets and CSS.
1.2 `npm install react-router zustand`.
1.3 `.env.example` with `VITE_API_BASE_URL`, then `cp .env.example .env`.
1.4 `src/index.css`: palette variables and the base, layout, card, form, button, feedback and badge styles. Mobile first, with one `min-width: 640px` step.
1.5 `main.jsx` wraps `<App />` in `<BrowserRouter>`. `components/Layout.jsx` adds the header and container.

## 2. Auth
2.1 `services/api.js`: the `request()` wrapper and the exported auth and link functions.
2.2 `context/authStore.js`: a Zustand store with the `persist` middleware (`link-manager-auth`).
2.3 `pages/LoginPage.jsx`, with its loading and error states.
2.4 `App.jsx`: `ProtectedRoute`, `PublicOnlyRoute` and the catch-all redirect.

## 3. Links list
3.1 `hooks/useLinks.js`.
3.2 `components/Spinner.jsx`, `ErrorMessage.jsx`, `StatusBadge.jsx`, `LinkCard.jsx`.
3.3 `pages/LinksPage.jsx` with the loading, error, empty and list states.

## 4. Docs
4.1 Root `README.md`: add a "Frontend (dev)" block.
4.2 `specs/tech-stack.md`: note the `react-router` package and oxlint.
4.3 Mark Phase 3 done in `specs/roadmap.md` once every check passes.

## 5. Validate & commit
5.1 Run every check in [`validation.md`](validation.md).
5.2 Commit on the branch: `Phase 3: frontend foundation, login & links list`.
