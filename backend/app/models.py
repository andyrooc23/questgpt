from __future__ import annotations

from typing import Any, Dict, List
from pydantic import BaseModel


class NewGameRequest(BaseModel):
    name: str
    player_class: str


class NewGameResponse(BaseModel):
    game_id: str
    narration: Dict[str, Any]
    state: Dict[str, Any]


class ActRequest(BaseModel):
    game_id: str
    text: str


class ActResponse(BaseModel):
    narration: Dict[str, Any]
    state: Dict[str, Any]
    turn_summary: str
    suggested_actions: List[str]


class StateResponse(BaseModel):
    state: Dict[str, Any]
