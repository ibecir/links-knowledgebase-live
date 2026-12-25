---
type: topics
summary: "The three things done with an LLM wiki"
updated: 2026-12-24
---

# Ingest, query and lint

- **Ingest:** read a new source and update every page it touches, often 10 to 15.
- **Query:** answer from the wiki, and save good answers as new pages.
- **Lint:** look for contradictions, old claims, pages nothing links to, and gaps.

An `index.md` lists the pages and a `log.md` records what happened.

## Experience from the comments
- One person tested it on 20 blog posts. Ingest was worth more than query: it exposed 13 real errors in the posts. The wiki saved context only at that size, not with 6 posts.
- Several people wrote scripts for the lint, because broken links and missing index entries can be checked without a model.

Part of [[LLM Wiki]]. Lint is the main defence against [[Knowledge drift]].

**From:** [[Karpathy]]
