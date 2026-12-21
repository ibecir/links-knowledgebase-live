# Phase 0 — Repo skeleton: Plan

Work on branch `feature/phase-0-repo-skeleton`. All paths are relative to the repo root. See [`requirements.md`](requirements.md) for scope and decisions.

## 1. Backend skeleton
1.1 Create `backend/app/__init__.py` (empty).
1.2 Create empty `__init__.py` in `backend/app/models/`, `schemas/`, `routers/`, `services/`.
1.3 Create `backend/tests/__init__.py` (empty).
1.4 Create `backend/alembic/.gitkeep`.

## 2. Frontend skeleton
2.1 Create `frontend/src/{components,pages,hooks,services,context}/`.
2.2 Add an empty `.gitkeep` to each of the five folders.

## 3. Root `.gitignore`
3.1 Write the Python, Node, Environment and OS/editor sections listed in `requirements.md`.
3.2 Make sure `!.env.example` comes **after** the `.env.*` rule so sample files stay tracked.

## 4. `README.md` stub
4.1 Add the title, a one-paragraph description and links to the three constitution files.
4.2 Add the note "Run instructions will be added in Phase 13."

## 5. `CLAUDE.md` agent guide
5.1 Add the "Read first" list of specs.
5.2 Summarize the non-negotiables and constraints, linking to `tech-stack.md` rather than duplicating it.
5.3 Describe the workflow: branch naming, spec directory per phase, current phase only, mark phase done in the roadmap.

## 6. Validate, update roadmap, commit
6.1 Run every check in [`validation.md`](validation.md).
6.2 In `specs/roadmap.md`, mark Phase 0 as done (e.g. `### Phase 0 — Repo skeleton ✅`).
6.3 Commit on the branch: `Phase 0: repo skeleton, .gitignore, README, CLAUDE.md`.
