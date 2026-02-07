from __future__ import annotations

from typing import Any, Dict

ENCOUNTER_TEMPLATES = {
    "wolf": {"hp": 6, "ac": 12, "atk": 3, "dmg": 4},
    "bandit": {"hp": 8, "ac": 13, "atk": 4, "dmg": 5},
    "skeleton": {"hp": 7, "ac": 12, "atk": 3, "dmg": 4},
}


def spawn_encounter(enc_type: str) -> Dict[str, Any]:
    if enc_type in ENCOUNTER_TEMPLATES:
        return {
            "type": "enemy",
            "name": enc_type,
            "enemy": {"name": enc_type, **ENCOUNTER_TEMPLATES[enc_type]},
        }
    if enc_type == "merchant":
        return {"type": "merchant", "name": "merchant", "inventory": ["potion"]}
    if enc_type == "locked_door":
        return {"type": "locked_door", "name": "locked_door"}
    if enc_type == "shrine":
        return {"type": "shrine", "name": "shrine"}
    return {"type": "none"}
