# Phase 13 — Links MCP server: Plan

Work on branch `feature/phase-13-links-mcp`. See [`requirements.md`](requirements.md) for scope and decisions. If the implementation has to differ from the specs, change the spec first.

## 1. Specs
1.1 Update `roadmap.md`, `mission.md` and `tech-stack.md`, and write this folder.
1.2 Commit: `Phase 13: replan and specs for the links MCP server`.

## 2. Backend
2.1 `mcp` in `requirements.txt`; `MCP_PUBLIC_HOST` in `config.py` and `.env.example`.
2.2 Move the service errors from `main.py` to `errors.py`, so the API and the tools share their messages.
2.3 `mcp_server.py`: the token check and the four tools.
2.4 The `/mcp` route in `main.py`, started and stopped with the app.
2.5 Tests in `tests/test_mcp.py`.

## 3. Connection and docs
3.1 `link-manager` in `.mcp.json`.
3.2 `README.md`: getting a token, connecting, and what deployment needs.
3.3 The MCP SDK in the library table of `/docs-check`.
3.4 Commit: `Phase 13: links MCP server`.

## 4. Validation
4.1 Run `/docs-check`, then `/ui-check`.
4.2 Add a token and restart Claude Code.
4.3 Run every check in [`validation.md`](validation.md) and record the results there.
4.4 Mark Phase 13 done in `specs/roadmap.md` and commit.
