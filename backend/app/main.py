from __future__ import annotations

import json
import time
import uuid
from typing import Any, Dict

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from .db import get_conn, init_db
from .models import ActRequest, ActResponse, NewGameRequest, NewGameResponse, StateResponse
from .engine import rules
from .llm import client as llm_client

load_dotenv()

app = FastAPI(title="questgpt")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def _startup() -> None:
    init_db()


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


@app.post("/new_game", response_model=NewGameResponse)
def new_game(req: NewGameRequest) -> NewGameResponse:
    seed = int(time.time()) % 1_000_000
    game_id = str(uuid.uuid4())
    state, engine_result = rules.new_game(req.name, req.player_class, seed)

    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO games (id, created_at, updated_at, status, seed, state_json) VALUES (?, ?, ?, ?, ?, ?)",
        (game_id, _now(), _now(), "active", seed, json.dumps(state)),
    )
    conn.commit()
    conn.close()

    narration = llm_client.narrate(engine_result).model_dump()
    return NewGameResponse(game_id=game_id, narration=narration, state=state)


@app.post("/act", response_model=ActResponse)
def act(req: ActRequest) -> ActResponse:
    conn = get_conn()
    cur = conn.cursor()
    row = cur.execute("SELECT state_json FROM games WHERE id = ?", (req.game_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Game not found")

    state: Dict[str, Any] = json.loads(row["state_json"])
    intent = llm_client.parse_intent(req.text).model_dump()
    engine_result = rules.step(state, intent)
    narration = llm_client.narrate(engine_result).model_dump()

    turn_index = int(state.get("turn_index", 0))
    state["turn_index"] = turn_index + 1

    cur.execute(
        "UPDATE games SET state_json = ?, updated_at = ? WHERE id = ?",
        (json.dumps(state), _now(), req.game_id),
    )
    cur.execute(
        "INSERT INTO turns (game_id, turn_index, player_text, engine_result_json, narration_json, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (
            req.game_id,
            turn_index,
            req.text,
            json.dumps(engine_result),
            json.dumps(narration),
            _now(),
        ),
    )

    conn.commit()
    conn.close()

    return ActResponse(
        narration=narration,
        state=state,
        turn_summary=engine_result.get("message", ""),
        suggested_actions=engine_result.get("suggested_actions", []),
    )


@app.get("/state/{game_id}", response_model=StateResponse)
def get_state(game_id: str) -> StateResponse:
    conn = get_conn()
    cur = conn.cursor()
    row = cur.execute("SELECT state_json FROM games WHERE id = ?", (game_id,)).fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Game not found")
    return StateResponse(state=json.loads(row["state_json"]))
