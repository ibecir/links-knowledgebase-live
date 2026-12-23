# n8n workflows for Link Manager

Six workflows: five find broken links ([what each one does, and what counts as broken](../specs/2026-12-22-n8n-link-health/requirements.md)), and one emails people when a link is shared with them ([details](../specs/2026-12-22-share-notifications/requirements.md)).

| File | Name in n8n | Starts | Needs |
|------|-------------|--------|-------|
| `check-links.json` | LM · Check links | Called by the others | |
| `scan-database-links.json` | LM · Scan database links | By hand, or by the daily email | Link Manager DB |
| `fill-missing-titles.json` | LM · Fill in missing titles | Daily at 07:00 | Link Manager DB |
| `daily-broken-links-email.json` | LM · Daily broken links email | Daily at 08:00 | Link Manager DB, Gmail |
| `google-sheet-report.json` | LM · Google Sheet report | A form, or `/sheet-report` in Claude Code | Google Sheets |
| `share-notification.json` | LM · Share notification | Called by the backend after a share | Link Manager webhook, Gmail |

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
Importing again updates the same workflows and **switches them off**, so publish them again afterwards. It also replaces changes made in the editor, including the chosen credentials and the email settings. To leave the others alone, import a single file:
```bash
docker cp n8n/workflows/share-notification.json n8n-n8n-1:/tmp/share-notification.json
docker exec n8n-n8n-1 n8n import:workflow --input=/tmp/share-notification.json
```

Then create the credentials in n8n (**Credentials → Create**):
- **Postgres**, named `Link Manager DB`: host `host.docker.internal`, port `5432`, database `linkknoledgebase`, user `n8n_link_manager`, your password, SSL off. Select it in the Postgres nodes.
- **Google Sheets OAuth2**: select it in *Get tabs*, *Read rows* and *Write results*.
- **Gmail OAuth2**: select it in *Send email*, in both email workflows.
- **Header Auth**, named `Link Manager webhook`: name `X-Webhook-Secret`, value a long random string. Select it in *Webhook* of *LM · Share notification*.

## 3. Switch on
Publish in this order, because a workflow can only call one that is published:
1. LM · Check links
2. LM · Scan database links
3. The others, as you need them

### Share notifications
After publishing *LM · Share notification*, add these to `backend/.env` and restart the backend:
```
N8N_SHARE_WEBHOOK_URL=http://localhost:5678/webhook/link-manager-share
N8N_WEBHOOK_SECRET=<the value of the Header Auth credential>
```
Leave the URL empty to send no emails. The email's "Open in Link Manager" button signs the recipient in and uses `FRONTEND_ORIGIN`; while that is `localhost`, it only works on this computer.

### Google Sheet report from Claude Code
`/sheet-report <sheet url> [tab name]` runs *LM · Google Sheet report* through n8n's own MCP server and reports the result.

1. In n8n, publish *LM · Google Sheet report*. MCP access is already on in the workflow file.
2. In **Settings → Instance-level MCP**, choose **Connect** and open the **API key** tab. Copy the token now; n8n does not show it again.
3. Add it to `.claude/settings.local.json` in the repo root, next to what is already there. Never commit this file or put the token in `.mcp.json`:
   ```json
   { "env": { "N8N_MCP_TOKEN": "<your token>" } }
   ```
4. Restart Claude Code and approve the `n8n-mcp` server when it asks. `/mcp` shows whether it is connected.

The token gives access to everything your n8n user can do through MCP. If it leaks, rotate it on the same page.

## Sending to real users
In *LM · Daily broken links email* and *LM · Share notification*, the **Settings** node decides who gets the emails:
- `send_to_users` off (default): every email goes to `test_recipient`. If that is empty, the run stops.
- `send_to_users` on: every user with broken links, or every person a link is shared with, gets their own email.

Publish the workflow again after changing it.

## Changing a workflow
The files here are the source of truth. After changing a workflow in the editor, download it (**⋯ → Download**) over the file in `n8n/workflows/`, and make sure it holds no personal data, such as the test recipient, before committing.

## Good to know
- A link shared while n8n is off sends no email, then or later. The backend logs it, and the link is still under "Shared with me".
- The schedules only run while Docker and this computer are on. A missed run is not repeated.
- Private and local addresses are never requested. A public address that redirects to a private one is still followed.
- Results of single checks are not kept in n8n's execution list; the other workflows are.
