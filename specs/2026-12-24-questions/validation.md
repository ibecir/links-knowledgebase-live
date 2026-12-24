# Phases 14–15 — Questions: Validation

This phase is done and can be merged when **every** check below passes.

## 1. Automated tests
- [ ] `pytest`, `npm run lint` and `npm run build` pass.
- [ ] HTML is stripped; chunks are 1000 characters with 100 overlap.
- [ ] Private addresses are refused, also after a redirect.
- [ ] Ingesting again replaces the content; a failure keeps it; changing the url or deleting the link removes it.
- [ ] A user never gets content from another user's links, including links shared with them.
- [ ] With Ollama off, the API answers `503` with a readable message.
- [ ] The migration runs down and up.

## 2. With the real models
- [ ] A question about an ingested page gets a correct answer with that page as a source.
- [ ] A question the links do not answer is not answered from the model's own knowledge.
- [ ] Another user asking the same question gets nothing.

## 3. In the browser
- [ ] A saved link goes to `ingested` without reloading; a page that cannot be read shows `failed` and can be retried.
- [ ] The Questions tab works at 375, 768 and 1280px, with loading and error states.

## 4. Rules & scope
- [ ] The RAG logic is in one file.
- [ ] `/docs-check` and then `/ui-check` pass.

## 5. Git hygiene & sign-off
- [ ] Specs and implementation are separate commits; `git status` is clean.
- [ ] `specs/roadmap.md` marks the phase as done.
- [ ] Reviewer confirms checks 1–4 passed, and the branch is merged.
