# Phase 0 — Repo skeleton: Validation

Phase 0 is done and can be merged into `main` when **every** check below passes. Run the commands from the repo root.

## 1. Structure matches exactly
```bash
find backend frontend -type f | LC_ALL=C sort
```
Expected output (exactly these 12 lines, nothing more):
```
backend/alembic/.gitkeep
backend/app/__init__.py
backend/app/models/__init__.py
backend/app/routers/__init__.py
backend/app/schemas/__init__.py
backend/app/services/__init__.py
backend/tests/__init__.py
frontend/src/components/.gitkeep
frontend/src/context/.gitkeep
frontend/src/hooks/.gitkeep
frontend/src/pages/.gitkeep
frontend/src/services/.gitkeep
```
- [ ] Output matches.
- [ ] Every placeholder file is empty: `find backend frontend -type f -size +0` prints nothing.

## 2. Nothing out of scope
- [ ] None of these files exist:
  - `main.py`, `config.py`, `database.py`
  - `requirements.txt`, `alembic.ini`
  - `package.json`, `App.jsx`, `api.js`
  - `.env.example`

  Check 1 already covers this. As a quick extra check:
  ```bash
  find . -name main.py -o -name requirements.txt -o -name package.json -o -name '.env*' | grep -v '^./.git/'
  ```
  It should print nothing.

## 3. `.gitignore` works
```bash
git check-ignore -v backend/.venv/ frontend/node_modules/ backend/.env frontend/.env.local .DS_Store backend/app/__pycache__/
```
- [ ] All six paths are reported as ignored.

```bash
git check-ignore backend/.env.example frontend/.env.example; echo "exit=$?"
```
- [ ] Prints only `exit=1`, meaning the sample env files are **not** ignored.

## 4. Backend packages import
```bash
cd backend && python3 -c "import app, app.models, app.schemas, app.routers, app.services, tests" && echo OK
```
- [ ] Prints `OK`.

## 5. Docs
- [ ] `README.md` has the title, description, links to the three constitution files and the Phase 6 note.
- [ ] `CLAUDE.md` has the read-first list, non-negotiables, constraints and workflow.
- [ ] Every relative link in `README.md` and `CLAUDE.md` points to a file that exists.

## 6. Git hygiene
- [ ] `specs/roadmap.md` marks Phase 0 as done.
- [ ] `git status` is clean, so everything is committed on `feature/phase-0-repo-skeleton`.
- [ ] `git diff --stat main...HEAD` lists only these:
  - `.gitignore`, `README.md`, `CLAUDE.md`
  - the 12 skeleton files
  - `specs/roadmap.md`
  - `specs/2026-12-21-repo-skeleton/*`

## 7. Sign-off
- [ ] Reviewer confirms checks 1–6 passed.
- [ ] Merged into `main`. The next phase is Phase 1, Backend foundation & auth.
