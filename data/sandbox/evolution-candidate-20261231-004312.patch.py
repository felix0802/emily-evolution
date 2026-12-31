# Auto-generated code snippet by Emily Self-Modify
# Based on: 解耦近端/远端 KV 草稿（Bifocal）, 风险控制的 KV 缓存预算选择（BRACE-KV）
# Generated: 2026-12-31T00:43:12.015091

def bifocal_brace_kv_evolve(state, papers, budget_tokens=4096, risk_threshold=0.35):
    import math
    def _score(p):
        txt = (p.get("title", "") + " " + p.get("summary", "")).lower()
        return sum(1 for k in ("kv", "cache", "attention", "draft", "speculative", "memory") if k in txt)
    scored = sorted((( _score(p), p) for p in papers), key=lambda x: -x[0])
    near, far = [], []
    for s, p in scored:
        (near if s >= 2 else far).append(p)
    def _budget(items, cap):
        if not items:
            return []
        w = [max(1, _score(p)) for p in items]
        tot = sum(w)
        alloc = [max(64, int(cap * wi / tot)) for wi in w]
        scale = cap / max(1, sum(alloc))
        return [(p, max(64, int(a * scale))) for p, a in zip(items, alloc)]
    near_alloc = _budget(near, int(budget_tokens * 0.65))
    far_alloc = _budget(far, int(budget_tokens * 0.35))
    def _risk(p, tok):
        txt = (p.get("title", "") + " " + p.get("summary", "")).lower()
        r = 0.0
        if "benchmark" in txt or "eval" in txt:
            r += 0.2
        if tok > 1024:
            r += 0.15
        if "survey" in txt:
            r += 0.1
        return min(1.0, r)
    kept = []
    for p, tok in near_alloc + far_alloc:
        r = _risk(p, tok)
        if r <= risk_threshold:
            kept.append({"paper": p, "kv_budget": tok, "risk": round(r, 3), "tier": "near" if (p, tok) in near_alloc else "far"})
        else:
            kept.append({"paper": p, "kv_budget": max(64, tok // 2), "risk": round(r, 3), "tier": "degraded"})
    state.setdefault("kv_plan", []).extend(kept)
    state["kv_budget_used"] = sum(k["kv_budget"] for k in kept)
    state["bifocal_stats"] = {"near": len(near_alloc), "far": len(far_alloc), "kept": len(kept)}
    return kept

# 在 evolve() 中插入调用：
# kv_plan = bifocal_brace_kv_evolve(state, papers, budget_tokens=4096, risk_threshold=0.35)