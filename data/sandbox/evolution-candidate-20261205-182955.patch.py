# Auto-generated code snippet by Emily Self-Modify
# Based on: Recursive Self-Improvement (RSI), Neural Architecture Search (NAS), Structural Phase Transition in Neural Networks
# Generated: 2026-12-05T18:29:55.030452

def _rsi_nas_phase_transition(genome: dict, fitness_history: list, rng=None) -> dict:
    import random, math
    rng = rng or random.Random()
    layers = genome.get("layers", [{"units": 64, "act": "relu"}])
    if not layers:
        layers = [{"units": 64, "act": "relu"}]
    recent = fitness_history[-8:] if fitness_history else [0.0]
    trend = (recent[-1] - recent[0]) / max(1, len(recent) - 1) if len(recent) > 1 else 0.0
    variance = sum((x - sum(recent) / len(recent)) ** 2 for x in recent) / max(1, len(recent))
    phase = "ordered" if variance < 1e-4 else ("critical" if variance < 1e-2 else "chaotic")
    mutated = [dict(l) for l in layers]
    if phase == "critical":
        for _ in range(max(1, len(mutated) // 3)):
            op = rng.choice(["grow", "shrink", "swap_act", "insert", "drop"])
            idx = rng.randrange(len(mutated))
            if op == "grow":
                mutated[idx]["units"] = min(1024, int(mutated[idx]["units"] * rng.uniform(1.1, 1.6)))
            elif op == "shrink":
                mutated[idx]["units"] = max(8, int(mutated[idx]["units"] * rng.uniform(0.5, 0.9)))
            elif op == "swap_act":
                mutated[idx]["act"] = rng.choice(["relu", "tanh", "gelu", "silu", "leaky_relu"])
            elif op == "insert" and len(mutated) < 24:
                mutated.insert(idx, {"units": rng.choice([16, 32, 64, 128]), "act": rng.choice(["relu", "gelu"])})
            elif op == "drop" and len(mutated) > 1:
                mutated.pop(idx)
    elif phase == "chaotic":
        for l in mutated:
            l["units"] = max(8, int(l["units"] * 0.85))
    else:
        if trend > 0:
            mutated.append({"units": rng.choice([32, 64, 128]), "act": "gelu"})
    depth_penalty = 1.0 / (1.0 + 0.02 * len(mutated))
    width_penalty = 1.0 / (1.0 + 0.0005 * sum(l["units"] for l in mutated))
    score = (1.0 + max(0.0, trend)) * depth_penalty * width_penalty
    genome["layers"] = mutated
    genome["_rsi_meta"] = {
        "phase": phase,
        "trend": round(trend, 6),
        "variance": round(variance, 6),
        "score": round(score, 6),
        "depth": len(mutated),
        "width": sum(l["units"] for l in mutated),
    }
    return genome