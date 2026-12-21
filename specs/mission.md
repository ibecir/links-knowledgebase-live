# Mission — Link Manager

## Mission
Link Manager is a personal place to collect links that matter to you. Today it is a simple, fast tool for saving and organizing links. Tomorrow every saved link becomes part of **your own AI-queryable knowledge base**: you ask a question and get an answer grounded in the content you collected.

## Who it is for
People (students, researchers, developers) who save lots of articles, docs and references and later struggle to find or recall what was in them.

## Users & identity
- A user is identified **only by their email address**, which acts as the username. There is **no password and no OAuth**.
- Signing in = entering an email. The backend creates the user if it does not exist and returns a **JWT** used for stateless sessions.
- All data (links now, knowledge-base data later) is **owned by a user**. A user can only see and manage their own links.
- **Accepted trade-off:** without a password, identity is trust-based (anyone who knows an email can sign in as it). This is intentional for the scope of this project and must not be "fixed" by adding password auth or OAuth.

## Core capability (MVP)
Basic CRUD for links:
- **Create** a link: `url` (required, must be a valid http/https URL), `title` (optional), `description`/notes (optional).
- **Read** a list of the user's links (newest first) and a single link.
- **Update** a link's url, title or description.
- **Delete** a link.
- Every link has `status`, `created_at`, `updated_at`. A user cannot save the same URL twice.

## Link status lifecycle
| Status       | Meaning                                             | Used in |
|--------------|-----------------------------------------------------|---------|
| `pending`    | **Default.** Saved, not yet sent to the RAG service | MVP     |
| `processing` | Sent to the RAG service, ingestion in progress      | Future  |
| `ingested`   | Content is in the user's knowledge base             | Future  |
| `failed`     | Ingestion failed (can be retried)                   | Future  |

Flow: `pending → processing → ingested | failed` (`failed → processing` on retry). In the MVP every link stays `pending`; users do not set status manually.

## Future vision
1. **RAG ingestion** — each link is passed to a RAG service via an API call, which fetches its content and builds a per-user knowledge base.
2. **Ask your links** — users ask questions and receive answers grounded in (and citing) their saved links.
3. **MCP tool** — the Link Manager is exposed as an MCP server so AI assistants can add links, list links and query the knowledge base on the user's behalf.

The MVP must leave room for these (status field, service layer, per-user ownership) without building any of them early.

## Principles
- **Simple over clever.** Build the smallest thing that works; no speculative abstractions.
- **Clean, functional UI** over fancy UI. Mobile-first and responsive.
- **Predictable API.** JSON only, meaningful HTTP status codes, validated input and output.
- **Small steps.** Work is delivered in tiny, verifiable phases (see `roadmap.md`).

## Non-goals
- Password authentication, OAuth, social login, email verification.
- Complex state management libraries (Redux, MobX, etc.).
- Teams, sharing, roles or permissions beyond "a user owns their links".
- Over-engineering: microservices, message queues, caching layers, or UI frameworks in the MVP.
