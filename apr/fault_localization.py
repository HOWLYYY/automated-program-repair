import json
from pathlib import Path

def load_weights(benchmark_dir: str) -> dict[int, float]:
    p = Path(benchmark_dir) / "fault_localization.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    # keys might be strings in json; normalize to int
    return {int(k): float(v) for k, v in data.items()}

def weighted_line_choice(rng, weights: dict[int, float]) -> int:
    # weights: {line_number_1based: weight}
    items = [(ln, w) for ln, w in weights.items() if w > 0]
    if not items:
        return None
    total = sum(w for _, w in items)
    pick = rng.random() * total
    acc = 0.0
    for ln, w in items:
        acc += w
        if acc >= pick:
            return ln
    return items[-1][0]
