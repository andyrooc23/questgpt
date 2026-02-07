from __future__ import annotations

import time
from typing import Any, Dict, Tuple
from random import Random


CLASS_MODS = {
    "Fighter": {"str": 2, "dex": 0, "int": -1, "max_hp": 4},
    "Rogue": {"str": 0, "dex": 2, "int": 0, "max_hp": 2},
    "Mage": {"str": -1, "dex": 0, "int": 2, "max_hp": 1},
}


def _base_state(name: str, player_class: str, seed: int) -> Dict[str, Any]:
    base = {
        "player": {
            "name": name,
            "class": player_class,
            "hp": 10,
            "max_hp": 10,
            "str": 1,
            "dex": 1,
            "int": 1,
            "inventory": ["potion"],
            "gold": 5,
            "xp": 0,
            "level": 1,
        },
        "quest": {"step": 0, "notes": "Find the village elder."},
        "location": {"name": "Greenwood Trail", "biome": "forest"},
        "encounter": {"type": "none"},
        "log": {"last_outcome": ""},
        "rng": {"seed": seed, "step": 0},
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    mods = CLASS_MODS.get(player_class, CLASS_MODS["Fighter"])
    base["player"]["str"] += mods["str"]
    base["player"]["dex"] += mods["dex"]
    base["player"]["int"] += mods["int"]
    base["player"]["max_hp"] += mods["max_hp"]
    base["player"]["hp"] = base["player"]["max_hp"]
    return base


def new_game_state(name: str, player_class: str, seed: int) -> Dict[str, Any]:
    return _base_state(name, player_class, seed)


def _rng_from_state(state: Dict[str, Any]) -> Random:
    seed = state["rng"]["seed"]
    step = state["rng"]["step"]
    rng = Random(seed)
    for _ in range(step):
        rng.random()
    return rng


def rng_int(state: Dict[str, Any], a: int, b: int) -> int:
    rng = _rng_from_state(state)
    value = rng.randint(a, b)
    state["rng"]["step"] += 1
    return value


def rng_choice(state: Dict[str, Any], items: Tuple[Any, ...]) -> Any:
    rng = _rng_from_state(state)
    idx = rng.randint(0, len(items) - 1)
    state["rng"]["step"] += 1
    return items[idx]


def roll_d20(state: Dict[str, Any], mod: int) -> int:
    return rng_int(state, 1, 20) + mod
