# Phase 9 — Share notifications with n8n: Requirements

## Context
- **Roadmap phase:** Phase 9 (see [`../roadmap.md`](../roadmap.md)). New phase; RAG ingestion, Ask your links and MCP move to Phases 10–12.
- **Branch:** `feature/phase-9-share-notifications` (from `main`, once Phase 8 is merged).
- **Governing specs:** [`../mission.md`](../mission.md), [`../tech-stack.md`](../tech-stack.md).

Phase 7 shares links silently: recipients only find out by opening "Shared with me". Phase 8 brought n8n and Gmail into the project, so this phase uses them to tell people.

## Goal
When someone shares a link with a person or a team, each recipient gets an email with that link.

## When an email is sent
| Event | Who gets an email |
|-------|-------------------|
| Link shared with a person | That person, even if they have never signed in |
| Link shared with a team | Every member except the person sharing, one separate email each |
| Permission changed, share removed, member added to a team later | Nobody |

## The email
Who shared the link, its title and URL, "Can view" or "Can edit", the team's name when it was shared with a team, an "Open in Link Manager" button that signs the recipient in and opens "Shared with me", and a note naming the address to use. Without a title, the URL is shown instead. Recipients do not see each other's addresses.

## Flow
1. `POST /api/links/{id}/shares` saves the share and answers as before. The API contract does not change.
2. After the response, the backend posts to the n8n webhook. Without recipients (a team with no other members), it does not.
3. The workflow `LM · Share notification` checks the secret, answers immediately, and sends one Gmail message per recipient.

### Webhook message
The secret is sent in the `X-Webhook-Secret` header.
```json
{
  "shared_by": "alice@example.com",
  "permission": "view",
  "team": "Research",
  "link": { "title": "An article", "url": "https://example.com/article" },
  "app_url": "http://localhost:5173/open",
  "recipients": ["bob@example.com", "carol@example.com"]
}
```
`team` is `null` for a share with a person; `link.title` is `null` when the link has none. `app_url` is the existing `FRONTEND_ORIGIN` setting plus `/open`. The workflow adds each recipient's address: `/open?email=bob%40example.com`.

## Settings
| Where | Name | Purpose |
|-------|------|---------|
| `backend/.env` | `N8N_SHARE_WEBHOOK_URL` | The workflow's production webhook URL. Empty (default): no notifications |
| `backend/.env` | `N8N_WEBHOOK_SECRET` | Sent with every call. Required when the URL is set |
| Workflow, *Settings* node | `send_to_users`, `test_recipient` | As in the daily email: until `send_to_users` is on, every email goes to `test_recipient`, and the run stops if that is empty |

## Out of scope
- Retries or a queue for calls that fail.
- Email preferences, unsubscribe, a digest, or in-app notifications.
- Changes to the Share window.
- Staying signed in as two users in one browser.
- Limits on how many emails a user can cause (see Accepted risk).

## What is needed from you
- The **Gmail** credential from Phase 8.
- A **Header Auth** credential in n8n holding the secret, and the same secret in `backend/.env` (never in the repo or the chat).
- An address for test emails.

## Decisions
| # | Decision | Rationale |
|---|----------|-----------|
| D1 | The backend calls an n8n webhook | Your decision. Emails go out immediately, without n8n checking the database every minute. |
| D2 | Sharing never waits for the email or fails because of it | The share is what the user asked for. The call runs after the response with a short timeout, and failures are logged. |
| D3 | No retries: if n8n is off when someone shares, that email is lost | The cost of D1 without a queue. The link is still under "Shared with me". |
| D4 | The backend sends the recipients | It already knows the access rules, and n8n's database role needs no new rights. |
| D5 | A shared secret protects the webhook | Otherwise anyone who can reach n8n could send emails from your account. |
| D6 | Notifications are optional | The app still runs from a fresh clone without n8n. |
| D7 | Only a new share sends an email | It is the moment something new becomes available. Other changes would be noise. |
| D8 | The email always has a button to the app | Your decision. While `FRONTEND_ORIGIN` is `localhost`, the button works only on the computer running the app; the shared URL works for everyone. Once the app is hosted, changing `FRONTEND_ORIGIN` is enough. |
| D9 | The button signs in as the recipient, replacing any current session | Your decision. The email is about that person's links, so another session would show the wrong ones. The link only names the address and holds no token: anyone who knows an email can already sign in as it (see `mission.md`). |

## Accepted risk
Any signed-in user can make your Gmail account email any address by sharing a link with it. This is acceptable while the app runs locally. Add a limit before making it public.
