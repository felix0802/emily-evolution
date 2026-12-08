# Auto-generated code snippet by Emily Self-Modify
# Based on: 教师错误追踪（mistake tracing）, 离线 RL 遗忘审计（retained-data retraining 基准）
# Generated: 2026-12-08T12:30:08.004615

def audit_forgetting_and_trace_mistakes(evolve_state, retained_samples, llm_client, threshold=0.15):
    import json
    import math

    def _score(sample):
        try:
            resp = llm_client.evaluate(sample["input"], sample.get("context", ""))
            return float(resp.get("score", 0.0))
        except Exception:
            return 0.0

    retained_scores = [_score(s) for s in retained_samples]
    baseline = sum(retained_scores) / max(1, len(retained_scores))
    forgetting_gap = max(0.0, 1.0 - baseline)
    evict_candidates = [
        s["id"] for s, sc in zip(retained_samples, retained_scores)
        if sc < baseline - threshold
    ]

    mistake_traces = []
    for entry in evolve_state.get("recent_failures", [])[-20:]:
        trace = {
            "task_id": entry.get("task_id"),
            "stage": entry.get("stage", "unknown"),
            "error_type": entry.get("error_type", "generic"),
            "root_cause": entry.get("root_cause", ""),
            "corrective_hint": entry.get("hint", "")
        }
        mistake_traces.append(trace)

    grouped = {}
    for t in mistake_traces:
        key = (t["stage"], t["error_type"])
        grouped.setdefault(key, []).append(t)

    prioritized_fixes = sorted(
        grouped.items(),
        key=lambda kv: len(kv[1]),
        reverse=True
    )[:5]

    evolve_state["forgetting_audit"] = {
        "retained_baseline": round(baseline, 4),
        "forgetting_gap": round(forgetting_gap, 4),
        "evict_candidates": evict_candidates,
        "audit_passed": forgetting_gap < threshold
    }
    evolve_state["mistake_tracing"] = {
        "total_traced": len(mistake_traces),
        "top_patterns": [
            {"stage": k[0], "error_type": k[1], "count": len(v)}
            for k, v in prioritized_fixes
        ]
    }

    if not evolve_state["forgetting_audit"]["audit_passed"]:
        evolve_state.setdefault("rollback_queue", []).extend(evict_candidates)

    return evolve_state