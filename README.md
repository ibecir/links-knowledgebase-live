# Link Manager

Link Manager is a personal place to save the links that matter to you. Each user signs in with just their email and manages their own links (add, view, edit, delete). Later, every saved link will be sent to a RAG service to build a personal knowledge base you can ask questions about, and the app will be exposed as an MCP tool.

## Specs
- [Mission](specs/mission.md): what we're building and why
- [Tech stack](specs/tech-stack.md): technologies, structure and rules
- [Roadmap](specs/roadmap.md): implementation phases

## Running the app
Full run instructions will be added in Phase 6.

### Backend (dev)
Needs Python 3.13 (3.12+) and PostgreSQL 16+ running locally.

```bash
createdb linkknoledgebase
createdb linkknoledgebase_test          # used by pytest

cd backend
python3.13 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env                    # set DATABASE_URL user and JWT_SECRET
alembic upgrade head
uvicorn app.main:app --reload           # http://localhost:8000/docs
pytest
```
