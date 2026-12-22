# Phase 8 — Link health with n8n: Requirements

## Context
- **Roadmap phase:** Phase 8 (see [`../roadmap.md`](../roadmap.md)). New phase; RAG ingestion, Ask your links and MCP move to Phases 10–12, after share notifications (Phase 9).
- **Branch:** `feature/phase-8-n8n-link-health` (from `main`, which has Phase 7 merged).
- **Governing specs:** [`../mission.md`](../mission.md), [`../tech-stack.md`](../tech-stack.md).
- **Environment found:** n8n 3.7.4 in Docker (`n8n-n8n-1`, port 5678, clock in UTC). Postgres runs on the Mac and accepts connections from the container through `host.docker.internal`.

## Goal
Broken links are found automatically, in a Google Sheet on request and in Link Manager every day, and users hear about their own broken links by email.

## The workflows
| # | Name in n8n | Starts | Does |
|---|-------------|--------|------|
| 1 | `LM · Check links` | Called by 2, 3 and 5 | Takes URLs, returns `health`, `detail` and the page's title for each |
| 2 | `LM · Google Sheet report` | A form asking for the sheet's URL | Reads the sheet's links and writes the result next to each one |
| 3 | `LM · Scan database links` | By hand, or called by 4 | Checks every link in the database and stores its health |
| 4 | `LM · Daily broken links email` | Every day at 08:00 | Runs 3, then sends each user with broken links one email |
| 5 | `LM · Fill in missing titles` | Every day at 07:00 | Reads the page title for links that have none and saves it |

### 1. Check links
- Follows redirects, waits up to 15 seconds, and retries a failure twice before calling it broken.
- Checks a few links at a time, with a pause between batches, and reads only the start of each page.
- After a timeout, the last try asks for the headers only, so a large file is not mistaken for a broken link.

| Result | When |
|--------|------|
| `ok` | The final answer is 2xx |
| `broken` | 404, 410, any other 4xx not listed below, 5xx, unknown host, refused connection, timeout, invalid certificate, or not an http/https URL |
| `unsure` | 401, 403, 407, 429, 451 or 999: the site is there but refuses automated checks |
| `unsure` | The name lookup failed temporarily, e.g. because this computer is offline |
| `unsure` | The address is on the local machine or a private network; it is not requested |

### 2. Google Sheet report
- The form takes the sheet's URL and, optionally, the tab's name (default: the first tab).
- The first row holds the headers. Links are read from a column named `url`, `link` or `links` in any letter case.
- Writes `health`, `detail` and `checked_at` on the same row, adding the columns if needed. Other columns are not touched, and a second run overwrites the previous result.
- Without a link column, the form ends with a clear message.

### 3. Scan database links
- Checks each distinct URL once, even when several users saved it, and updates every link that has it.
- Writes only `health`, `health_detail` and `health_checked_at`. `status` and `updated_at` do not change.
- If a link's url changes during the scan, its result is discarded.

### 4. Daily broken links email
- One email per user, listing only links they own: title, URL, reason. No broken links, no email.
- Two settings in the workflow keep test runs away from real users: until `send_to_users` is turned on, every email goes to `test_recipient`, and the run stops if that is empty.

### 5. Fill in missing titles
- Only for links with no title whose health is not `broken`. Uses workflow 1, which also reads the title. HTML pages only; the title is trimmed to 255 characters.
- Never overwrites a title, including one the user adds while the workflow runs.

## App changes
- `links.health`, `links.health_detail`, `links.health_checked_at` + migration.
- The three fields are returned with every link (own and shared), cannot be sent by clients, and return to `unchecked` when the url changes.
- Link cards show a red "Broken" badge with the reason and the date of the check. `ok`, `unsure` and `unchecked` show nothing.

## Out of scope
- Deleting or repairing broken links automatically.
- A "check now" button in the app, and any call from the app to n8n.
- Email preferences or unsubscribe, and reporting a shared link to its recipients.
- Alerts when a workflow itself fails; n8n's execution list shows it.
- Hiding this computer's network from every trick: a public address that redirects to a private one is still followed. Nothing from the answer is shown except a page title.
- Making n8n reachable from the internet, or running it for this project.

## What is needed from you
- **Google Sheets** and **Gmail** credentials, added in the n8n editor (never in the repo or the chat).
- A sheet to test with, and an address for test emails.

Workflows 1, 3 and 5 need neither and are fully tested first.

## Decisions
| # | Decision | Rationale |
|---|----------|-----------|
| D1 | Broken links are recorded in a new `health` field, **not** in `status` | You asked for the status to be updated. `status` already tracks RAG ingestion, where `failed` means "ingestion failed, can be retried". Sharing the field would make Phase 10 retry dead links, and a working link would lose its RAG status. |
| D2 | A third result, `unsure` | Sites such as LinkedIn refuse automated checks. Reporting those as broken would make the email untrustworthy. |
| D3 | The daily email runs the scan itself | One schedule, one check per link a day, and the email always uses fresh results. |
| D4 | The checking logic is one sub-workflow | The sheet and the database use the same definition of broken. |
| D5 | n8n writes to the database directly, as a role with minimal rights | Your request. The API only serves one signed-in user at a time, and an admin API would be more to build and protect. |
| D6 | Workflow files live in the repo and are imported with the CLI | They are reviewed and versioned like code. The CLI needs no API key. |
| D7 | Missing titles is the extra workflow | It uses the same data and tools, and makes link lists readable where only a URL was saved. |
| D8 | Schedules use the `Europe/Sarajevo` time zone, set in each workflow | The n8n container's clock is in UTC. |
