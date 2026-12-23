# Phase 9 — Share notifications with n8n: Validation

This phase is done and can be merged into `main` when **every** check below passes. Sections 1 and 2 send no email.

## 1. Backend tests
`pytest -q` passes, and covers:
- [ ] Sharing with a person makes one call with that recipient, including an email that has never signed in.
- [ ] Sharing with a team makes one call with every member except the person sharing, whether or not they own the team.
- [ ] A team with no other members makes no call.
- [ ] The message has the fields in the requirements, `app_url` follows `FRONTEND_ORIGIN`, and the call carries the secret.
- [ ] Refused shares (`400`, `403`, `404`, `409`, `422`), changed permissions and removed shares make no call.
- [ ] When n8n is unreachable, times out or answers with an error, the share is saved and returns `201`.
- [ ] Without a webhook URL no call is made. A URL without a secret is refused at startup.

## 2. Workflow, without sending
- [ ] A call with a missing or wrong secret is refused and starts no run.
- [ ] A team share with two recipients produces two emails, each addressed to one person.
- [ ] Until `send_to_users` is on, every email is addressed to `test_recipient`, and an empty one stops the run.
- [ ] A title containing HTML is shown as text; a link without a title shows its URL.

## 3. End to end, with Gmail
Run both apps against a temporary database.
- [ ] Sharing with a person from the UI delivers one email to the test recipient, with the right link, sender and permission.
- [ ] Sharing with a team of three delivers two emails, both naming the team.
- [ ] The email is readable on a phone, its link opens, and its button opens "Shared with me" on this computer.
- [ ] The button signs in as the recipient, both when signed out and when signed in as someone else, and leaves no email in the address bar.
- [ ] With n8n stopped, sharing from the UI is as fast as before and shows no error; the backend logs the failure.

## 4. Rules & scope
- [ ] The repo contains no secrets and no test recipient.
- [ ] No new dependencies, no migration, and no new rights for `n8n_link_manager`.
- [ ] Other workflows and credentials in n8n are untouched, and nothing was published without your approval.

## 5. Git hygiene & sign-off
- [ ] Specs and implementation are separate commits; `specs/roadmap.md` marks Phase 9 as done; `git status` is clean.
- [ ] Reviewer confirms checks 1–4 passed, and the branch is merged. The next phase is Phase 10, RAG ingestion.
