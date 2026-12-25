# Deployment

| Part | Where | Managed by |
|------|-------|------------|
| Database | DigitalOcean PostgreSQL | created by hand, filled once by `scripts/migrate-db.sh` |
| Backend, frontend | Render, free plan | Terraform (this folder), run by hand |
| Deploying code | GitHub Actions | `.github/workflows/deploy.yml`, on every merge to `main` |

Render never deploys on its own. A merge runs the tests, deploys that commit's backend, then its frontend, and checks `/api/health`. If a step fails, the rest does not run.

Never commit `terraform.tfstate`, `terraform.tfvars` or `backend/.env.production`. All three are gitignored and hold secrets. Keep the state file: without it, Terraform no longer knows what it created.

## Setup

### 1. Database
1. In DigitalOcean, create a new, empty database, PostgreSQL 17 or newer. If trusted sources are on, add your computer.
2. Create `backend/.env.production`:
   ```
   TARGET_DATABASE_URL=postgresql://USER:PASSWORD@HOST:25060/DATABASE?sslmode=require
   ```
3. From the project folder, run `./scripts/migrate-db.sh`. It creates the tables, copies the local rows and compares the counts. It stops if the target already has data.

### 2. Accounts
1. **Render:** connect GitHub and allow access to this repository. Get an API key, and the workspace id (`tea-…`).
2. **OpenRouter:** create an API key, and in the privacy settings allow free models that may train on prompts.
3. **DigitalOcean**, if trusted sources are on: add the outbound IP ranges of Render's Frankfurt region.

### 3. Render services
The code to deploy must be on `main` first.
```bash
cd infra
cp terraform.tfvars.example terraform.tfvars   # fill in both values
export RENDER_API_KEY=rnd_... RENDER_OWNER_ID=tea-...
terraform init
terraform apply
```

### 4. GitHub Actions
Still in `infra/`:
```bash
gh secret set RENDER_API_KEY      # asks for the value
gh variable set RENDER_API_SERVICE_ID --body "$(terraform output -raw api_service_id)"
gh variable set RENDER_APP_SERVICE_ID --body "$(terraform output -raw app_service_id)"
gh variable set API_URL --body "$(terraform output -raw api_url)"
gh variable set APP_URL --body "$(terraform output -raw app_url)"
```

## Changing something
- **Code:** merge to `main`.
- **A setting or model:** edit `infra/`, then `terraform apply`. After changing the embedding model, ingest every link again.

## Limits
- The backend sleeps after 15 minutes without traffic, and takes about a minute to wake.
- OpenRouter's free models allow 20 requests a minute and 50 a day. When one is down, ingesting and Questions answer `503`; the rest of the app works.
- Login needs only an email, so anyone who knows a user's email can see that user's links.
- n8n runs only locally: no link checks or share emails in production.

## Removing everything
1. In `infra/`: `terraform destroy`.
2. Delete `infra/terraform.tfstate*`, `infra/terraform.tfvars` and `backend/.env.production`. Do this **before** reverting: the revert removes the Terraform rules from `.gitignore`, and the repository is public.
3. Revert the merge commit: `git revert -m 1 <commit>`.
4. Delete the DigitalOcean database, the GitHub secret and variables, and the API keys.
