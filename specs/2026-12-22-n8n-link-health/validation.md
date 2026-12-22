# Phase 8 — Link health with n8n: Validation

This phase is done and can be merged into `main` when **every** check below passes. Sections 1–4 need no Google account.

## 1. App
- [ ] The migration runs up, down and up again, and `alembic check` finds no differences.
- [ ] `pytest`, `npm run lint` and `npm run build` pass.
- [ ] New links are `unchecked`; clients cannot set the health fields (`422`); changing the url resets them, and changing only the title does not.
- [ ] A broken link shows the badge and reason on My links and Shared with me; other links show no badge.

## 2. Check links
- [ ] Each case returns the result in the requirements: 200, redirect to 200, 404, 410, 500, 401, 403, 429, timeout, unknown host, `ftp://`, `localhost` and a private address.
- [ ] A page that fails once and then works is `ok`.
- [ ] One bad URL does not stop the others.

## 3. Database workflows
Run against a temporary database.
- [ ] After a scan, every link has a health and a check time, and `status` and `updated_at` are unchanged.
- [ ] The same URL saved by two users is requested once and updated for both.
- [ ] Missing titles are filled in; existing titles are unchanged; a page without a title is left alone.
- [ ] As `n8n_link_manager`: updating `links.url`, deleting a link, and reading `teams` are refused.

## 4. Daily email, without sending
- [ ] Two users with broken links produce two emails, each with only that user's links. A user without broken links produces none.
- [ ] Until `send_to_users` is on, every email is addressed to `test_recipient`, and an empty one stops the run.
- [ ] A title containing HTML is shown as text.

## 5. With Google credentials
- [ ] A sheet with working and broken links gets the right `health`, `detail` and `checked_at` on each row, and other columns are unchanged. A second run adds no columns or rows.
- [ ] A sheet without a link column stops with a clear message.
- [ ] The daily email arrives at the test recipient and is readable on a phone.

## 6. Rules & scope
- [ ] All five workflows are imported, and none was switched on without your approval.
- [ ] The repo contains no secrets, and importing the files again updates the workflows instead of duplicating them.
- [ ] Existing workflows and credentials in n8n are untouched.

## 7. Git hygiene & sign-off
- [ ] Specs and implementation are separate commits; `specs/roadmap.md` marks Phase 8 as done; `git status` is clean.
- [ ] Reviewer confirms checks 1–6 passed, and the branch is merged. The next phase is Phase 9, share notifications.
