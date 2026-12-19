# CA Intel: AI-Powered CA Query Intelligence & Risk Management

An agentic AI system that helps Chartered Accountant (CA) firms handle client queries. It classifies a query, retrieves relevant Indian tax law with citations, scores compliance risk, recommends a suitable CA, and sends the report to a human CA for approval.

**Use cases (in priority order):**
1. Income tax notices (full pipeline)
2. ITR filing queries
3. TDS queries

> Status: early development. Services are stubs that return fake data until each owner replaces them.

## Architecture (pipeline)

```
React dashboard -> FastAPI -> PostgreSQL (case)
                     |
                  LangGraph workflow:
   query_intel -> retrieve -> draft_answer -> guardrail -> risk -> assign
                     |
        Human CA review -> tasks & deadlines -> dashboard
```

## Tech stack

| Layer | Tool |
|---|---|
| Frontend | React (Vite) |
| Backend | FastAPI, Pydantic, SQLAlchemy |
| Workflow | LangGraph |
| Database | PostgreSQL with pgvector (Docker) |
| LLM | Ollama (local Qwen) with Groq/Gemini as fallback |

## Prerequisites

Install these first:

- Git
- Python 3.11 or newer
- Node.js 20 LTS (for the frontend)
- Docker Desktop (must be **running** before you start)

On Windows, use **Git Bash** for all commands below.

## Quick start

### 1. Clone and configure

```bash
git clone https://github.com/aarya257/ca-intel.git
cd ca-intel
cp .env.example .env
```

`.env` holds your local settings and is never committed. The defaults work for local development.

### 2. Start the database

```bash
docker compose up -d
docker compose ps
```

The `db` service should show as running.

### 3. Run the backend

```bash
cd backend
python -m venv .venv
source .venv/Scripts/activate     # Windows Git Bash
# source .venv/bin/activate       # Mac / Linux
pip install -r requirements.txt
uvicorn app.main:app --reload
```

When you see `Application startup complete`, open:

- http://127.0.0.1:8000/health returns `{"status":"ok"}`
- http://127.0.0.1:8000/docs is the interactive API page

The database tables are created automatically on startup.

### 4. Try it

In `/docs`:

1. `POST /cases` with `{"query_text": "I received a notice under section 143(1) for AY 2024-25"}`, then copy the `id`.
2. `POST /cases/{case_id}/analyse` with that id to run the workflow and get a report.

### 5. Frontend

Not added yet. Owner: M5.

## Project structure

```
ca-intel/
├── backend/
│   └── app/
│       ├── main.py              # FastAPI app
│       ├── core/                # config, auth, logging
│       ├── db/                  # models and DB session
│       ├── schemas/             # SHARED Pydantic contracts
│       ├── api/                 # API routes
│       ├── workflow/            # LangGraph pipeline
│       └── services/
│           ├── ingestion/       # PDF parsing, OCR, PII redaction
│           ├── query_intel/     # classifier and field extractor
│           └── llm/             # LLM client wrapper
├── frontend/                    # React app
├── ml/                          # notebooks, training, baselines
├── data/                        # datasets (raw data is git-ignored)
├── eval/                        # evaluation sets and scripts
└── docs/                        # architecture and design docs
```

## Module owners

| Module | Folder | Owner |
|---|---|---|
| Backend, workflow, DB, deadlines | `backend/app/workflow`, `db`, `api`, `services/deadlines` | M1 |
| Ingestion and query intelligence | `services/ingestion`, `services/query_intel` | M2 |
| Legal RAG | `services/retrieval` | M3 |
| Risk and assignment | `services/risk`, `services/assignment` | M4 |
| Frontend and DevOps | `frontend/` | M5 |

## How to work on a module

Each service folder has a **stub**, a function that returns fake data in the correct shape.

1. Open your service folder under `backend/app/services/`.
2. **Keep the function name, inputs and return type.** Replace only the inside.
3. If you need to change a data shape, edit `backend/app/schemas/contracts.py` through a small PR that everyone approves.

## Git workflow

Never push directly to `main`.

```bash
git checkout main
git pull
git checkout -b feat/<member>-<task>      # example: feat/m3-corpus-manifest
# ... make changes ...
git status                                # check for stray files first
git add .
git commit -m "feat: short description"
git push -u origin feat/<member>-<task>
```

Then open a Pull Request on GitHub, request a review, and **Squash and merge** once approved.

**Rules:**
- Use short-lived branches (2-3 days) and small PRs (under about 300 lines).
- Commit prefixes: `feat:`, `fix:`, `docs:`, `chore:`.
- Run `git checkout main && git pull` before starting new work.
- Never run `git push --force` on shared branches.
- Never commit `.env`, API keys, real notices, PII, PDFs or model files. Share data through the team drive and document it in `data/README.md`.

## Troubleshooting

| Problem | Fix |
|---|---|
| `env file ... .env not found` | Run `cp .env.example .env` in the project root |
| Docker "cannot connect" error | Start Docker Desktop and wait for "Engine running" |
| Port 5432 already in use | Stop your local Postgres, or change the port in `docker-compose.yml` and `.env` |
| `Could not import module "app.main"` | Run `uvicorn` from inside the `backend/` folder |
| `No module named ...` | Activate the venv and run `pip install -r requirements.txt` |
| `password authentication failed` | Run `docker compose down -v` then `docker compose up -d` (this wipes the local DB) |

## Documentation

- `docs/architecture.md`: system design
- `docs/notice-types.md`: notice reference table
- `docs/eval-plan.md`: evaluation and baseline comparison│           ├── risk/            # risk features and model
│           ├── assignment/      # CA matching
│           ├── deadlines/       # deadline engine

