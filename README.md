# questgpt

Solo, text-based fantasy chat RPG MVP monorepo with a deterministic engine and an LLM narrator interface (stubbed). This is intentionally minimal and not production-ready.

## Structure
- `backend/` FastAPI app + deterministic game engine + SQLite persistence
- `frontend/` Next.js (App Router) text-only UI
- `training/` stub data/scripts (no training run on macOS)
- `scripts/dev.sh` run backend + frontend together

## Requirements (macOS)
- Python 3.11
- Node.js 18+
- `pnpm` installed (`npm i -g pnpm`)

## Run (Backend)
```bash
cd backend
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
./run_dev.sh
```
Backend will start on `http://localhost:8000`.

## Run (Frontend)
```bash
cd frontend
pnpm install
cp .env.example .env.local
./run_dev.sh
```
Frontend will start on `http://localhost:3000`.

## Run Both
```bash
./scripts/dev.sh
```

## Notes
- SQLite DB lives at `backend/app/app.db` and is created automatically.
- No proprietary keys are included. Use `.env.example` for configuration.
- The engine is deterministic and owns the game state. The LLM is used for intent parsing + narration only.
