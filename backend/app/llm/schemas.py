from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel


class IntentParse(BaseModel):
    type: str
    target: Optional[str] = None
    item: Optional[str] = None
    tone: Optional[str] = None


class Narration(BaseModel):
    narration: str
    npc_dialogue: Optional[str] = None
    suggested_actions: List[str]
