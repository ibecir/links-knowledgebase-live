# CLAUDE.md

Guide for AI agents working on Link Manager.

## Read first
1. [specs/mission.md](specs/mission.md): what we're building, for whom, and the non-goals
2. [specs/tech-stack.md](specs/tech-stack.md): stack, folder structure, API, data model, styling, rules
3. [specs/roadmap.md](specs/roadmap.md): the phases, in order

## Non-negotiables
See `tech-stack.md` for the details.
- **Backend:** Python, FastAPI, SQLAlchemy, Pydantic, Alembic, pytest.
- **Frontend:** React, Vite and Zustand. Every API call goes through `src/services/api.js`.
- **Database:** PostgreSQL, installed locally.
- **Styling:** the warm Google palette from `tech-stack.md`.
- **Auth:** login with email only and stateless JWT sessions. Every link is owned by one user, who can share it with other users and teams.

## Constraints
- **Do not** implement password authentication or OAuth.
- **Do not** add complex state management libraries.
- **Do not** over-engineer.
- **Do** keep the UI clean and functional over fancy.

## Workflow
1. Work on one roadmap phase per branch: `feature/phase-N-short-name`.
2. Each phase has a spec folder `specs/YYYY-MM-DD-feature-name/` with:
   - `requirements.md`: scope, decisions and context
   - `plan.md`: numbered task groups
   - `validation.md`: checks that must pass before merging
3. Implement **only** the current phase. Anything out of scope goes to a later phase.
4. After implementing a feature that can affect the app, run the `/ui-check` skill (Playwright MCP). It checks that nothing broke and that the app works on phones. A phase is not done until it passes.
5. When every check in `validation.md` passes, mark the phase done in `specs/roadmap.md`.
