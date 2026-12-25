# Phase 16 — Deployment: Validation

Checks 1 and 3–5 must pass before the branch is merged. Check 2 waits until OpenRouter's free embedding model works again; the user decided on 2026-12-25 to stay on free models and deploy without waiting. Check 6 needs the merged code, so it is done right after; the phase is done when 2 and 6 pass too.

## 1. Automated tests
- [x] `pytest`, `npm run lint` and `npm run build` pass.
- [x] Without a key, with a refused request, a timeout, or an error inside a `200` response, the API answers `503` with a readable message.
- [x] Page requests go to the address that was checked, with the right host name, also after a redirect.
- [x] The migration runs down and up.

## 2. With the real models
- [ ] A question about an ingested page gets a correct answer with that page as a source.
- [ ] A question the links do not answer is not answered from the model's own knowledge.
- [ ] A very long page can be ingested.

## 3. Database copy (against a throwaway local database)
- [x] First copy and repeated copy give the same row counts as the source.
- [x] A wrong confirmation or a wrong URL changes nothing.
- [x] No password is printed, and no dump file is left behind.

## 4. Terraform and workflow
- [x] `terraform fmt -check` and `terraform validate` pass.
- [x] No state, variables file or secret can be committed.

## 5. Rules & scope
- [ ] `/docs-check` and then `/ui-check` pass.
- [ ] Specs and implementation are separate commits; `git status` is clean.

## 6. Live
- [ ] The copied links are there after signing in.
- [ ] Adding a link, asking a question and reloading `/teams` work, without CORS errors.
- [ ] A second `terraform plan` shows no changes.
- [ ] Merging a PR redeploys the backend and the frontend through GitHub Actions, and nothing else does.
- [ ] `specs/roadmap.md` marks the phase as done.

## Results (2026-12-25)
- **Automated:** `pytest` 230 passed; lint and build pass; the migration ran down and up on the test database.
- **Database copy:** tested against a second, temporary PostgreSQL 17 server with a password containing special characters. Also refused: the local server, a wrong password, text that is not a URL, and `linkknoledgebase` itself as the connection. Not tested against DigitalOcean.
- **Terraform:** `fmt` and `validate` pass. `plan` and `apply` need the user's Render account.
- **`/docs-check`:** no defects. Applied one patch update, FastAPI 0.168.5.
- **`/ui-check`:** existing features and the layout at 375, 768 and 1280px pass, on the temporary copy of the app. The `503` message shows in the Questions tab and, after clicking Ingest, on the link card. **Not run:** a successful ingest and answer, because of the next point.
- **Real models, not passed yet:** both free embedding models on OpenRouter failed on every try (NVIDIA: "DEGRADED function cannot be invoked"), so nothing could be ingested. `nemotron-3.5-lightning:free` answers and refused a question its context did not cover. It replaced Nemotron 3 Ultra, which returned `404`. Gemma was rate-limited (`429`).
- **Copy script** changed to read both connection strings from `backend/.env`, and tested again with made-up credentials.
- **Secrets moved to GitHub:** the workflow script was run against a fake Render API: success, failed deploy, missing secret, refused key, unknown service, and a deploy that does not start. Every failure ends the run with an error, and no secret is printed. The live app answers, and CORS allows its frontend.
