# n8n workflows for Link Manager

Five workflows that find broken links. What each one does, and what counts as broken, is in [`specs/2026-12-22-n8n-link-health/requirements.md`](../specs/2026-12-22-n8n-link-health/requirements.md).

| File | Name in n8n | Starts | Needs |
|------|-------------|--------|-------|
| `check-links.json` | LM · Check links | Called by the others | |
| `scan-database-links.json` | LM · Scan database links | By hand, or by the daily email | Link Manager DB |
| `fill-missing-titles.json` | LM · Fill in missing titles | Daily at 07:00 | Link Manager DB |
| `daily-broken-links-email.json` | LM · Daily broken links email | Daily at 08:00 | Link Manager DB, Gmail |
| `google-sheet-report.json` | LM · Google Sheet report | A form | Google Sheets |

Built for n8n 3.7 in Docker. The commands use the container name `n8n-n8n-1`; run them from the repo root.

## 1. Database role
After `alembic upgrade head`, create the role n8n connects with. Choose a password and keep it for step 2:
```bash
psql -d linkknoledgebase -v password='<password>' -f n8n/setup.sql
```

## 2. Import
```bash
docker cp n8n/workflows/. n8n-n8n-1:/tmp/link-manager
docker exec n8n-n8n-1 n8n import:workflow --separate --input=/tmp/link-manager
```
Importing again updates the same workflows and **switches them off**, so publish them again afterwards. It also replaces changes made in the editor, including the chosen credentials and the email settings.

Then create the credentials in n8n (**Credentials → Create**):
- **Postgres**, named `Link Manager DB`: host `host.docker.internal`, port `5432`, database `linkknoledgebase`, user `n8n_link_manager`, your password, SSL off. Select it in the Postgres nodes.
- **Google Sheets OAuth2**: select it in *Get tabs*, *Read rows* and *Write results*.
- **Gmail OAuth2**: select it in *Send email*.

## 3. Switch on
Publish in this order, because a workflow can only call one that is published:
1. LM · Check links
2. LM · Scan database links
3. The others, as you need them

## Sending to real users
In *LM · Daily broken links email*, the **Settings** node decides who gets the emails:
- `send_to_users` off (default): every email goes to `test_recipient`. If that is empty, the run stops.
- `send_to_users` on: every user with broken links gets their own email.

Publish the workflow again after changing it.

## Changing a workflow
The files here are the source of truth. After changing a workflow in the editor, download it (**⋯ → Download**) over the file in `n8n/workflows/`, and make sure it holds no personal data, such as the test recipient, before committing.

## Good to know
- The schedules only run while Docker and this computer are on. A missed run is not repeated.
- Private and local addresses are never requested. A public address that redirects to a private one is still followed.
- Results of single checks are not kept in n8n's execution list; the other workflows are.
