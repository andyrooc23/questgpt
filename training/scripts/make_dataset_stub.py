import json
from pathlib import Path

out = Path(__file__).parent.parent / "data" / "sample_train.jsonl"

examples = [
    {"input": "I attack the wolf.", "intent": {"type": "attack"}},
    {"input": "I defend.", "intent": {"type": "defend"}},
]

with out.open("w", encoding="utf-8") as f:
    for ex in examples:
        f.write(json.dumps(ex) + "\n")

print(f"Wrote {out}")
