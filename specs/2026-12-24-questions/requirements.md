# Phases 14–15 — Questions: Requirements

## Context
- **Roadmap phase:** Phases 14–15 (see [`../roadmap.md`](../roadmap.md)). They were planned as ingestion and questions through an external RAG API; they are now one phase, with the RAG inside the backend.
- **Branch:** `feature/phase-14-15-questions` (from `feature/phase-13-links-mcp`).
- **Governing specs:** [`../mission.md`](../mission.md), [`../tech-stack.md`](../tech-stack.md).
- **Reference:** [ibecir/simple-rag](https://github.com/ibecir/simple-rag).

## Goal
A user types a question in the Questions tab and gets an answer from the content of their own saved links.

## Scope

### In scope
- The `link_embeddings` table.
- Ingesting a link: after it is saved in the app, and from a button on its card.
- The Questions tab: answer and source links.

### Out of scope
- Searching links shared with the user.
- Chat history, follow-up questions and streaming answers.
- PDFs, and pages that need a login or JavaScript.
- An MCP tool for questions (Phase 16), and ingesting links saved through MCP by themselves.

## Decisions
| # | Decision | Rationale |
|---|----------|-----------|
| D1 | RAG in one file, `rag_service.py` | Requested: simple, not spread over many files |
| D2 | `nomic-embed-text:latest` and `llama3.2:latest` on local Ollama | Requested; nothing leaves the machine |
| D3 | Chunks of 1000 characters, 100 overlap; ranking 70% similarity, 30% keywords; best 5 chunks | As in the reference repo |
| D4 | No HNSW or GIN index, unlike the reference | Every search is filtered to one user, and pgvector filters after scanning an HNSW index. Exact search misses nothing and is fast at this size |
| D5 | The app's page starts ingestion after saving | No background jobs or polling. Links saved through MCP, or whose URL was changed by an editor, wait for the button |
| D6 | A failed ingest keeps the earlier content | A site being down for a moment should not empty the knowledge base |
| D7 | Sources are always shown | The model is small and can be wrong; the user can check |

## Known limits
- The address of a page is checked before it is opened, and looked up again when connecting. A hostile DNS server could answer differently the second time. Close this before deploying (Phase 16).
