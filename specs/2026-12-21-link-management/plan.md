# Phases 4–6 — Link management UI, mobile polish & docs: Plan

Work on branch `feature/phase-4-6-link-management`. Paths are relative to the repo root. See [`requirements.md`](requirements.md) for scope and decisions.

## 1. Add & edit (Phase 4)
1.1 `frontend/src/hooks/useLinks.js`: add `createLink`, `updateLink` and `deleteLink` actions. They call `api.js`, update the list locally and rethrow errors.
1.2 `frontend/src/components/LinkForm.jsx`: the fields, client validation, server error display, saving state and Cancel.
1.3 `frontend/src/pages/LinksPage.jsx`: an "Add link" button and the inline add card. The empty state's hint points at it.
1.4 `frontend/src/components/LinkCard.jsx`: an Edit button that switches the card into `LinkForm`.

## 2. Delete & mobile polish (Phase 5)
2.1 `LinkCard`: the Delete button, the inline confirmation, the "Deleting…" state and the error.
2.2 `frontend/src/index.css`: styles for the form fields, field errors, action rows, the danger button and the page header row, plus a 40px minimum button height.
2.3 Check the layout at 375, 768 and 1280px.

## 3. Integration & docs (Phase 6)
3.1 Rewrite the root `README.md`: prerequisites, databases, backend, frontend, checks, configuration table, troubleshooting.
3.2 Compare `backend/.env.example` with `app/config.py`, and `frontend/.env.example` with `api.js`.
3.3 Clone the branch into a temporary folder and follow the README using temporary databases and ports. Run `pytest`, lint, build and the UI.
3.4 Two-user end-to-end check: see [`validation.md`](validation.md) §2.

## 4. Specs
4.1 `specs/roadmap.md`: merge Phases 4–6 under one heading and mark it done once every check passes.
4.2 `specs/tech-stack.md`: add `LinkForm` behaviour to the frontend rules.

## 5. Validate & commit
5.1 Run every check in [`validation.md`](validation.md).
5.2 Commit on the branch: `Phases 4–6: add/edit/delete links, mobile polish & docs`.
