# Phase 16 — Deployment: Plan

Work on branch `feature/phase-16-deployment`. See [`requirements.md`](requirements.md) for scope and decisions. If the implementation has to differ from the specs, change the spec first.

## 1. Specs
1.1 Update `roadmap.md`, `mission.md`, `tech-stack.md` and `CLAUDE.md`, and write this folder.
1.2 Commit: `Phase 16: replan and specs for the deployment`.

## 2. OpenRouter
2.1 `OPENROUTER_API_KEY` in `config.py` and `.env.example`.
2.2 `rag_service.py`: embeddings and answers through OpenRouter; `OllamaError` becomes `AIError`.
2.3 Migration: `vector(2048)`, old vectors deleted, ingested links back to `pending`.
2.4 Page requests go to the checked address.
2.5 Tests; `ollama` removed from `requirements.txt`, the README and the `/docs-check` table.

## 3. Database copy
3.1 `scripts/copy_db_to_digitalocean.sh`, tested against a throwaway local database.

## 4. Render
4.1 `terraform/`: backend, frontend, variables, outputs. State and `terraform.tfvars` in `.gitignore`.
4.2 `.github/workflows/deploy.yml`.
4.3 README: "Deploying".

## 5. Before merging
5.1 Check the real models with the user's key.
5.2 Run `/docs-check`, then `/ui-check`.
5.3 Run checks 1–5 in [`validation.md`](validation.md) and record the results there.

## 6. Going live
6.1 The user copies the database, merges, runs Terraform and adds the deploy hooks to GitHub.
6.2 Run check 6 on the live app. Mark the phase done in a second, small PR; merging it also checks the redeploy.
