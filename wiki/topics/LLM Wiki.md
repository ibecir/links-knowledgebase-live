---
type: topics
summary: "A wiki that an LLM writes and keeps up to date from your sources"
updated: 2026-12-24
---

# LLM Wiki

A pattern by [[Andrej Karpathy]]. Instead of searching raw documents for every question, as in [[RAG]], an LLM reads each source once and builds a lasting set of linked pages.

## Three layers
1. **Raw sources**, which are never changed.
2. **The wiki**, written by the LLM.
3. **The schema**, the rules the LLM follows.

The work is done in three steps: [[Ingest, query and lint]]. People read it in [[Obsidian]], and the LLM is an agent such as Claude Code: [[AI agents]].

This vault is built with the same pattern. It is a way to make a [[Personal knowledge base]], related in spirit to the [[Memex]]. Its main risk is [[Knowledge drift]].

**From:** [[Karpathy]]
