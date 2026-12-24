# Phases 14–15 — Questions: Plan

Work on branch `feature/phase-14-15-questions`. See [`requirements.md`](requirements.md) for scope and decisions. If the implementation has to differ from the specs, change the spec first.

## 1. Specs
1.1 Update `roadmap.md`, `mission.md` and `tech-stack.md`, and write this folder.
1.2 Commit: `Phases 14-15: replan and specs for Questions`.

## 2. Backend
2.1 `ollama`, `pgvector` and `beautifulsoup4` in `requirements.txt`.
2.2 `LinkEmbedding` model and migration.
2.3 `rag_service.py`: fetch, chunk, embed, ingest, answer.
2.4 `POST /api/links/{id}/ingest` and `POST /api/questions`; `503` when Ollama is not available.
2.5 Changing a link's url deletes its embeddings and resets its status.
2.6 Tests in `tests/test_rag.py`.

## 3. Frontend
3.1 `ingestLink` and `askQuestion` in `api.js`.
3.2 Ingest after saving, and the button on the user's own cards.
3.3 `QuestionsPage` and its place in the navigation.

## 4. Docs
4.1 `README.md`: Ollama and pgvector. New libraries in the `/docs-check` table.
4.2 Commit: `Phases 14-15: Questions`.

## 5. Validation
5.1 Run `/docs-check`, then `/ui-check`.
5.2 Run every check in [`validation.md`](validation.md) and record the results there.
5.3 Mark the phase done in `specs/roadmap.md` and commit.
