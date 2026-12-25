# Mission — Link Manager

## Mission
Link Manager is a personal place to collect links that matter to you, and to share them with the people and teams you choose. It is a simple, fast tool for saving, organizing and sharing links, and your saved links form **your own AI-queryable knowledge base**: you ask a question and get an answer grounded in the content you collected.

## Who it is for
People (students, researchers, developers) who save lots of articles, docs and references and later struggle to find or recall what was in them.

## Users & identity
- A user is identified **only by their email address**, which acts as the username. There is **no password and no OAuth**.
- Signing in = entering an email. The backend creates the user if it does not exist and returns a **JWT** used for stateless sessions.
- All data (links and their ingested content) is **owned by a user**. A user sees their own links plus the links shared with them; nobody else's. Only the owner can delete or share a link.
- **Accepted trade-off:** without a password, identity is trust-based (anyone who knows an email can sign in as it). This is intentional for the scope of this project and must not be "fixed" by adding password auth or OAuth.

## Core capability (MVP)
Basic CRUD for links:
- **Create** a link: `url` (required, must be a valid http/https URL), `title` (optional), `description`/notes (optional).
- **Read** a list of the user's links (newest first) and a single link.
- **Update** a link's url, title or description.
- **Delete** a link.
- Every link has `status`, `created_at`, `updated_at`. A user cannot save the same URL twice.

## Teams & sharing
- A user can **create teams** and add members by email. The creator owns the team: only they rename it, delete it, or add and remove members. Members can leave.
- A link's owner can **share it with any number of users and teams**. Any member of a team, not only its owner, can share their own links with it.
- Each share is **can view** (see and open the link) or **can edit** (also change its url, title and description). When a link reaches someone in several ways, the strongest permission wins.
- Sharing with, or adding to a team, an email that has never signed in creates that user; what was shared is there when they sign in.
- When a link is shared, each recipient gets **an email with the link**: the person, or every member of the team except the one sharing. Being added to a team, or a changed or removed share, sends no email.
- Shared links are shown separately from the user's own links.

## Link status lifecycle
| Status       | Meaning                                             |
|--------------|-----------------------------------------------------|
| `pending`    | **Default.** Saved, content not read yet, or the URL changed since |
| `processing` | The page is being read                              |
| `ingested`   | Content is in the user's knowledge base             |
| `failed`     | The page could not be read (can be retried)         |

This status is only about RAG ingestion. Whether the link still works is its **health**, below.

Flow: `pending → processing → ingested | failed`. The owner can ingest a link again at any time. Users do not set status manually.

## Link health
Links stop working over time. An automation checks every saved link once a day and records its health:

| Health | Meaning |
|--------|---------|
| `unchecked` | **Default.** Not checked yet, or the URL changed since the last check |
| `ok` | The page opens |
| `broken` | The page is gone, the site does not exist, or it keeps failing |
| `unsure` | The site answered but refused the check (login needed, bots blocked). Never reported as broken |

A user with broken links gets **one email a day** listing their own. Links shared with them are reported to the link's owner only.

## Questions
A user asks a question in the **Questions** tab and gets an answer based on the content of their saved links, with the links it used.
- Only the user's **own** links are searched. Links shared with them, or owned by anyone else, never are.
- A link's content is read when it is saved in the app, and again when the owner asks for it.
- The pages' text and the questions are sent to AI models through OpenRouter. The models are free ones, whose providers may log what they receive or train on it.
- Pages that need a login or JavaScript cannot be read.

## AI assistants (MCP)
The Link Manager has its own MCP server, so AI assistants can create, read, update and delete links on a user's behalf. It has one tool for each. An assistant signs in with the user's token and can do exactly what that user can do in the app, no more. For now it accepts only local connections; later others will be able to connect to it.

## Future vision
- **Public MCP server** — the MCP server is deployed so others can connect, and can also query the knowledge base.

## Principles
- **Simple over clever.** Build the smallest thing that works; no speculative abstractions.
- **Clean, functional UI** over fancy UI. Mobile-first and responsive.
- **Predictable API.** JSON only, meaningful HTTP status codes, validated input and output.
- **Small steps.** Work is delivered in tiny, verifiable phases (see `roadmap.md`).

## Non-goals
- Password authentication, OAuth, social login, email verification.
- Complex state management libraries (Redux, MobX, etc.).
- Roles or permissions beyond team owner/member and can view/can edit.
- Public links, invitations to accept, and email notifications other than the daily broken-links report and the email about a newly shared link.
- Over-engineering: microservices, message queues, caching layers, or UI frameworks in the MVP.
