# Phase 16 — Deployment: Validation

Checks 1–5 must pass before the branch is merged. Check 6 needs the merged code, so it is done right after; the phase is done when it passes too.

## 1. Automated tests
- [ ] `pytest`, `npm run lint` and `npm run build` pass.
- [ ] Without a key, with a refused request, a timeout, or an error inside a `200` response, the API answers `503` with a readable message.
- [ ] Page requests go to the address that was checked, with the right host name, also after a redirect.
- [ ] The migration runs down and up.

## 2. With the real models
- [ ] A question about an ingested page gets a correct answer with that page as a source.
- [ ] A question the links do not answer is not answered from the model's own knowledge.
- [ ] A very long page can be ingested.

## 3. Database copy (against a throwaway local database)
- [ ] First copy and repeated copy give the same row counts as the source.
- [ ] A wrong confirmation or a wrong URL changes nothing.
- [ ] No password is printed, and no dump file is left behind.

## 4. Terraform and workflow
- [ ] `terraform fmt -check` and `terraform validate` pass.
- [ ] No state, variables file or secret can be committed.

## 5. Rules & scope
- [ ] `/docs-check` and then `/ui-check` pass.
- [ ] Specs and implementation are separate commits; `git status` is clean.

## 6. Live
- [ ] The copied links are there after signing in.
- [ ] Adding a link, asking a question and reloading `/teams` work, without CORS errors.
- [ ] A second `terraform plan` shows no changes.
- [ ] Merging a PR redeploys the backend and the frontend through GitHub Actions, and nothing else does.
- [ ] `specs/roadmap.md` marks the phase as done.
