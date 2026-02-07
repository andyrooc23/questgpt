from __future__ import annotations

import time
from typing import Any, Dict, List

from .state import new_game_state, roll_d20, rng_choice, rng_int
from .encounters import spawn_encounter

DC_EASY = 10
DC_MED = 13
DC_HARD = 16
DC_EPIC = 18


def new_game(name: str, player_class: str, seed: int) -> Dict[str, Any]:
    state = new_game_state(name, player_class, seed)
    result = {
        "type": "new_game",
        "message": f"{name} the {player_class} begins the journey.",
        "changes": {"location": state["location"]["name"]},
        "suggested_actions": ["Look around", "Check inventory", "Head north"],
    }
    state["log"]["last_outcome"] = result["message"]
    return state, result


def _player_mod(state: Dict[str, Any], stat: str) -> int:
    return int(state["player"].get(stat, 0))


def _attack_damage(state: Dict[str, Any], stat: str) -> int:
    base = rng_int(state, 1, 8)
    return base + _player_mod(state, stat)


def _enemy_attack(state: Dict[str, Any], enemy: Dict[str, Any], defending: bool) -> str:
    hit = roll_d20(state, enemy["atk"]) >= 12
    if not hit:
        return "The enemy misses you."
    dmg = max(1, enemy["dmg"] - (2 if defending else 0))
    state["player"]["hp"] = max(0, state["player"]["hp"] - dmg)
    return f"The enemy hits you for {dmg} damage."


def _resolve_combat(state: Dict[str, Any], intent_type: str, item: str | None) -> Dict[str, Any]:
    enemy = state["encounter"].get("enemy")
    if not enemy:
        return {"type": "combat", "message": "No enemy is present.", "suggested_actions": []}

    lines: List[str] = []
    defending = False

    if intent_type == "attack":
        roll = roll_d20(state, _player_mod(state, "str"))
        if roll >= enemy["ac"]:
            dmg = _attack_damage(state, "str")
            enemy["hp"] = max(0, enemy["hp"] - dmg)
            lines.append(f"You strike the {enemy['name']} for {dmg} damage.")
        else:
            lines.append("Your attack misses.")
    elif intent_type == "defend":
        defending = True
        lines.append("You brace for impact.")
    elif intent_type == "use_item" and item == "potion":
        if "potion" in state["player"]["inventory"]:
            state["player"]["inventory"].remove("potion")
            heal = 5
            state["player"]["hp"] = min(state["player"]["max_hp"], state["player"]["hp"] + heal)
            lines.append("You drink a potion and recover 5 HP.")
        else:
            lines.append("You fumble for a potion, but have none.")
    elif intent_type == "flee":
        if roll_d20(state, _player_mod(state, "dex")) >= DC_MED:
            state["encounter"] = {"type": "none"}
            return {
                "type": "combat",
                "message": "You escape the fight.",
                "suggested_actions": ["Catch your breath", "Move on"],
            }
        lines.append("You fail to escape.")
    else:
        lines.append("You hesitate, doing nothing.")

    if enemy["hp"] <= 0:
        state["encounter"] = {"type": "none"}
        state["player"]["xp"] += 5
        lines.append(f"The {enemy['name']} falls. You gain 5 XP.")
        return {
            "type": "combat",
            "message": " ".join(lines),
            "suggested_actions": ["Search the area", "Continue forward"],
        }

    enemy_line = _enemy_attack(state, enemy, defending)
    lines.append(enemy_line)

    if state["player"]["hp"] <= 0:
        return {
            "type": "combat",
            "message": "You collapse. The world fades.",
            "suggested_actions": ["Start a new game"],
        }

    return {
        "type": "combat",
        "message": " ".join(lines),
        "suggested_actions": ["Attack", "Defend", "Use potion", "Flee"],
    }


def _resolve_noncombat(state: Dict[str, Any]) -> Dict[str, Any]:
    roll = rng_int(state, 1, 100)
    if roll <= 40:
        enc = rng_choice(state, ("wolf", "bandit", "skeleton"))
        state["encounter"] = spawn_encounter(enc)
        return {
            "type": "encounter",
            "message": f"A {enc} emerges on the path.",
            "suggested_actions": ["Attack", "Defend", "Flee"],
        }
    if roll <= 55:
        state["encounter"] = spawn_encounter("merchant")
        return {
            "type": "merchant",
            "message": "A traveling merchant offers wares.",
            "suggested_actions": ["Trade", "Ask for rumors", "Move on"],
        }
    if roll <= 70:
        state["encounter"] = spawn_encounter("locked_door")
        return {
            "type": "locked_door",
            "message": "You find a locked door carved into a hill.",
            "suggested_actions": ["Pick the lock", "Force it", "Leave"],
        }
    if roll <= 80:
        state["encounter"] = spawn_encounter("shrine")
        return {
            "type": "shrine",
            "message": "A quiet shrine hums with faint light.",
            "suggested_actions": ["Pray", "Rest", "Move on"],
        }

    state["quest"]["step"] += 1
    return {
        "type": "progress",
        "message": "You make steady progress on the trail.",
        "suggested_actions": ["Keep going", "Check map"],
    }


def step(state: Dict[str, Any], intent: Dict[str, Any]) -> Dict[str, Any]:
    encounter_type = state.get("encounter", {}).get("type", "none")
    result: Dict[str, Any]

    if encounter_type == "enemy":
        result = _resolve_combat(state, intent.get("type", "other"), intent.get("item"))
    elif encounter_type == "merchant":
        state["encounter"] = {"type": "none"}
        result = {
            "type": "merchant",
            "message": "You chat with the merchant and move on.",
            "suggested_actions": ["Continue", "Check inventory"],
        }
    elif encounter_type == "locked_door":
        check = roll_d20(state, _player_mod(state, "dex"))
        if check >= DC_HARD:
            state["encounter"] = {"type": "none"}
            state["player"]["gold"] += 5
            result = {
                "type": "locked_door",
                "message": "You pick the lock and find 5 gold.",
                "suggested_actions": ["Continue", "Count coins"],
            }
        else:
            state["encounter"] = {"type": "none"}
            result = {
                "type": "locked_door",
                "message": "The lock resists. You move on.",
                "suggested_actions": ["Continue"],
            }
    elif encounter_type == "shrine":
        state["encounter"] = {"type": "none"}
        state["player"]["hp"] = min(state["player"]["max_hp"], state["player"]["hp"] + 3)
        result = {
            "type": "shrine",
            "message": "You feel restored by the shrine's calm.",
            "suggested_actions": ["Continue"],
        }
    else:
        result = _resolve_noncombat(state)

    state["log"]["last_outcome"] = result["message"]
    state["updated_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    return result
