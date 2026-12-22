# Phase 8 — Link health with n8n: Plan

Work on branch `feature/phase-8-n8n-link-health`. See [`requirements.md`](requirements.md) for scope and decisions. Nothing after group 1 starts before the specs are approved.

## 1. Specs
1.1 Update `mission.md`, `tech-stack.md` and `roadmap.md`, and write this folder.
1.2 Approval, then commit: `Phase 8: specs for link health with n8n`.

## 2. App: link health
2.1 `models/link.py`: `LinkHealth` and the three columns; migration with an explicit enum drop in the downgrade.
2.2 `schemas/link.py`: return the fields. `services/link_service.py`: reset them when the url changes.
2.3 Tests for defaults, read-only fields, the reset, and shared links.
2.4 `LinkCard`: the "Broken" badge and reason.

## 3. Database access for n8n
3.1 `n8n/setup.sql`: the `n8n_link_manager` role with column-level rights. The password is passed in when it runs, not stored.
3.2 Create the `Link Manager DB` credential in n8n.

## 4. Workflows that need no Google account
4.1 `LM · Check links`, tested against a local server that returns each kind of answer.
4.2 `LM · Scan database links`.
4.3 `LM · Fill in missing titles`.
4.4 Import with the CLI and run each one on a temporary database.

## 5. Workflows that need Google
5.1 `LM · Google Sheet report` and `LM · Daily broken links email`, built and imported with their credentials left to choose.
5.2 Test everything up to the Google steps, including the email's content.
5.3 Once the credentials are added: test with a real sheet and the test recipient.

## 6. Docs, validation & commit
6.1 `n8n/README.md`: setup, credentials, import, publishing, and turning off the test recipient. Link it from the root `README.md`.
6.2 Run every check in [`validation.md`](validation.md) and mark Phase 8 done in `specs/roadmap.md`.
6.3 Commit: `Phase 8: link health with n8n`.
