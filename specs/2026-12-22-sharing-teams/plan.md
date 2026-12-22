# Phase 7 — Teams & link sharing: Plan

Work on branch `feature/phase-7-sharing-teams`. See [`requirements.md`](requirements.md) for scope and decisions. If the implementation has to differ from the specs, change the spec first.

## 1. Specs
1.1 Update `mission.md`, `tech-stack.md`, `roadmap.md` and `CLAUDE.md`, and write this folder.
1.2 Commit: `Phase 7: specs for teams & link sharing`.

## 2. Models & migration (`backend/`)
2.1 `app/models/team.py` (`Team`, `TeamMember`) and `app/models/link_share.py` (`SharePermission`, `LinkShare`), exported from `app/models/__init__.py`.
2.2 Autogenerate the migration and review it. The downgrade must also drop the `share_permission` type.
2.3 On the test database: upgrade, downgrade one step, upgrade, `alembic check`.

## 3. Teams API (`backend/app/`)
3.1 `schemas/auth.py`: move email normalization into a reusable `NormalizedEmail` type.
3.2 `schemas/team.py`, `services/team_service.py`, `routers/teams.py`.
3.3 Removing a member also deletes that member's shares with the team (D7).
3.4 `main.py`: register the router and the exception handlers.

## 4. Sharing API (`backend/app/`)
4.1 `services/link_service.py`: effective permission, `get_link` for recipients, `update_link` with `edit`, owner-only `delete_link`, and the editor's duplicate error (D11).
4.2 `schemas/share.py`, `services/share_service.py`, `routers/shares.py`.
4.3 Register the shares router **before** the links router, so `/links/shared` is not read as a link id.

## 5. Backend tests
5.1 Move the login and create-link helpers from `test_links.py` to shared test setup.
5.2 `tests/test_teams.py` and `tests/test_shares.py`: every case in [`validation.md`](validation.md) §2.

## 6. Frontend (`frontend/src/`)
6.1 `services/api.js`: a function per endpoint. `hooks/useList.js`: move the fetch, loading and error state out of `useLinks`, so every list hook shares it.
6.2 `Layout` navigation, the `/shared` and `/teams` routes, `LinkTabs`.
6.3 `useTeams`, `TeamsPage`, `TeamCard`, and `TextForm` (one-field form: create team, rename team, add member).
6.4 `useShares`, `ShareModal`, and the Share button on `LinkCard`.
6.5 `useSharedLinks`, `SharedLinksPage`, and sharing details and permissions on `LinkCard`.
6.6 `Modal` and `ConfirmModal`; move every form and confirmation into them, including add, edit and delete link (D13).
6.7 `index.css`: styles from the existing palette variables.

## 7. Docs, validation & commit
7.1 Update the feature description in the root `README.md`.
7.2 Run every check in [`validation.md`](validation.md).
7.3 Mark Phase 7 done in `specs/roadmap.md`.
7.4 Commit: `Phase 7: teams & link sharing`.
