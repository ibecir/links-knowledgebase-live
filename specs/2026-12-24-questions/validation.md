# Phases 14–15 — Questions: Validation

This phase is done and can be merged when **every** check below passes.

## 1. Automated tests
- [x] `pytest`, `npm run lint` and `npm run build` pass.
- [x] HTML is stripped; chunks are 1000 characters with 100 overlap.
- [x] Private addresses are refused, also after a redirect.
- [x] Ingesting again replaces the content; a failure keeps it; changing the url or deleting the link removes it.
- [x] A user never gets content from another user's links, including links shared with them.
- [x] With Ollama off, the API answers `503` with a readable message.
- [x] The migration runs down and up.

## 2. With the real models
- [x] A question about an ingested page gets a correct answer with that page as a source.
- [x] A question the links do not answer is not answered from the model's own knowledge.
- [x] Another user asking the same question gets nothing.

## 3. In the browser
- [x] A saved link goes to `ingested` without reloading; a page that cannot be read shows `failed` and can be retried.
- [x] The Questions tab works at 375, 768 and 1280px, with loading and error states.

## 4. Rules & scope
- [x] The RAG logic is in one file.
- [x] `/docs-check` and then `/ui-check` pass.

## 5. Git hygiene & sign-off
- [x] Specs and implementation are separate commits; `git status` is clean.
- [x] `specs/roadmap.md` marks the phase as done.
- [ ] Reviewer confirms checks 1–4 passed, and the branch is merged.

## Results (2026-12-24)
- **Automated:** `pytest` 223 passed; lint and build pass; the migration ran down and up on the test database.
- **Real models**, on the temporary copy of the app: Wikipedia, Python, PostgreSQL and IBU pages were ingested in 0.5 to 2.6 seconds each. Four questions about them got correct answers with the right page as a source. "Who won the 1998 football World Cup?" got "I don't know based on the saved links". A second user got nothing.
- **`/docs-check`:** no defects. Applied two patch updates, `httpx2` 2.18.2 and Vite 8.4.6. Context7 had slightly older docs than the installed `httpx2` and SQLAlchemy.
- **`/ui-check`:** every item passed at 375, 768 and 1280px. The `503` message was checked in the browser with a simulated response, and in `pytest` with a fake Ollama; the real Ollama was not stopped.
- **Seen, left as it is:** when the answer is "I don't know", the closest links are still listed under Sources, as in the reference repo.
