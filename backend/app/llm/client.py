from __future__ import annotations

import json
import os
from typing import Any, Dict

from .schemas import IntentParse, Narration


def _stub_intent(text: str) -> IntentParse:
    t = text.lower()
    if any(k in t for k in ["attack", "hit", "strike", "slash"]):
        return IntentParse(type="attack", target=None, item=None, tone="aggressive")
    if any(k in t for k in ["defend", "block", "guard"]):
        return IntentParse(type="defend", target=None, item=None, tone="cautious")
    if "potion" in t or "use" in t:
        return IntentParse(type="use_item", item="potion", target=None, tone="practical")
    if any(k in t for k in ["flee", "run", "escape"]):
        return IntentParse(type="flee", target=None, item=None, tone="afraid")
    return IntentParse(type="other", target=None, item=None, tone=None)


def _stub_narration(engine_result: Dict[str, Any]) -> Narration:
    narration = engine_result.get("message", "You continue onward.")
    suggested = engine_result.get("suggested_actions", [])
    return Narration(narration=narration, npc_dialogue=None, suggested_actions=suggested)


def _openai_call(messages: list[dict[str, str]], model: str) -> str:
    from openai import OpenAI

    client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
    resp = client.chat.completions.create(model=model, messages=messages, temperature=0.2)
    return resp.choices[0].message.content or "{}"


def parse_intent(text: str) -> IntentParse:
    mode = os.environ.get("LLM_MODE", "stub")
    if mode == "openai" and os.environ.get("OPENAI_API_KEY"):
        model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
        content = _openai_call(
            [
                {"role": "system", "content": "Return JSON only."},
                {"role": "user", "content": f"Parse intent from: {text}"},
            ],
            model,
        )
        try:
            return IntentParse.model_validate_json(content)
        except Exception:
            return _stub_intent(text)
    return _stub_intent(text)


def narrate(engine_result: Dict[str, Any]) -> Narration:
    mode = os.environ.get("LLM_MODE", "stub")
    if mode == "openai" and os.environ.get("OPENAI_API_KEY"):
        model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
        content = _openai_call(
            [
                {"role": "system", "content": "Return JSON only."},
                {"role": "user", "content": json.dumps(engine_result)},
            ],
            model,
        )
        try:
            return Narration.model_validate_json(content)
        except Exception:
            return _stub_narration(engine_result)
    return _stub_narration(engine_result)
