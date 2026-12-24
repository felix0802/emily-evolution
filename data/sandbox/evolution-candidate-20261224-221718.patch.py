# Auto-generated code snippet by Emily Self-Modify
# Based on: 世界模型课程学习, 响应压缩
# Generated: 2026-12-24T22:17:18.145138

def world_model_curriculum_evolve(state, papers, max_steps=5):
    import math
    def _difficulty(p):
        score = 0.0
        score += min(len(p.get("title", "")) / 120.0, 1.0) * 0.3
        score += min(len(p.get("summary", "")) / 2000.0, 1.0) * 0.4
        score += 0.3 if p.get("categories") else 0.0
        return max(0.05, min(1.0, score))
    def _compress(text, limit=280):
        text = " ".join(str(text).split())
        if len(text) <= limit:
            return text
        return text[: limit - 3].rstrip() + "..."
    ranked = sorted(papers, key=_difficulty)
    curriculum = []
    for i, p in enumerate(ranked[:max_steps]):
        d = _difficulty(p)
        stage = "warmup" if d < 0.35 else ("core" if d < 0.7 else "challenge")
        curriculum.append({
            "stage": stage,
            "difficulty": round(d, 3),
            "paper_id": p.get("id", ""),
            "title": _compress(p.get("title", ""), 120),
            "summary": _compress(p.get("summary", ""), 280),
        })
    state.setdefault("world_model", {})
    state["world_model"]["curriculum"] = curriculum
    state["world_model"]["avg_difficulty"] = round(
        sum(c["difficulty"] for c in curriculum) / max(1, len(curriculum)), 3
    )
    state["world_model"]["compression_ratio"] = round(
        sum(len(c["summary"]) for c in curriculum)
        / max(1, sum(len(p.get("summary", "")) for p in ranked[:max_steps])),
        3,
    )
    return curriculum