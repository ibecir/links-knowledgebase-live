# Phase 9 — Share notifications with n8n: Plan

Work on branch `feature/phase-9-share-notifications`, from `main` once Phase 8 is merged. See [`requirements.md`](requirements.md) for scope and decisions. If the implementation has to differ from the specs, change the spec first.

## 1. Settings (`backend/`)
1.1 `app/config.py` and `.env.example`: `N8N_SHARE_WEBHOOK_URL` and `N8N_WEBHOOK_SECRET`, empty by default. A URL without a secret stops the app at startup with a clear message.
1.2 `tests/conftest.py`: clear the webhook URL before the app is imported, so tests never send real emails.

## 2. Backend notification (`backend/app/`)
2.1 `services/notification_service.py`: build the webhook message for a new share, and post it with `httpx2` (already in `requirements.txt`). Log failures without raising them.
2.2 `routers/shares.py`: `create_share` builds the message while the database session is open, then sends it with FastAPI's `BackgroundTasks`.
2.3 `tests/test_notifications.py`: every case in [`validation.md`](validation.md) §1.

## 3. Workflow (`n8n/workflows/share-notification.json`)
3.1 Webhook (POST, header auth, answers immediately) → Settings → Write emails → Send email.
3.2 Reuse the Settings node, HTML escaping and Gmail node of `daily-broken-links-email.json`.
3.3 Import with the CLI, choose the credentials, and test everything up to the Gmail step first.
3.4 Publish after your approval, then test with the test recipient.

## 4. Docs, validation & commit
4.1 `n8n/README.md`: the workflow, its Header Auth credential, publishing, and sending to real users. Root `README.md`: the two settings.
4.2 Run every check in [`validation.md`](validation.md) and mark Phase 9 done in `specs/roadmap.md`.
4.3 Commit: `Phase 9: share notifications with n8n`.
