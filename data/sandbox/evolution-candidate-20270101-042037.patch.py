# Auto-generated code snippet by Emily Self-Modify
# Based on: 反事实增强路径推理, 几何鲁棒冲突感知决策
# Generated: 2027-01-01T04:20:37.370723

def counterfactual_path_reasoning(decision_candidates, context, depth=3):
    import itertools, math
    if not decision_candidates:
        return None
    def _score(cand):
        base = cand.get("score", 0.0)
        risk = cand.get("risk", 0.0)
        return base - risk * 0.5
    def _counterfactual(cand, ctx):
        alt = dict(cand)
        alt["score"] = cand.get("score", 0.0) * 0.85
        alt["risk"] = cand.get("risk", 0.0) * 1.15
        return alt
    paths = []
    for r in range(1, min(depth, len(decision_candidates)) + 1):
        for combo in itertools.combinations(decision_candidates, r):
            cf_combo = [_counterfactual(c, context) for c in combo]
            path_score = sum(_score(c) for c in cf_combo) / len(cf_combo)
            paths.append((path_score, combo))
    if not paths:
        return decision_candidates[0]
    paths.sort(key=lambda x: x[0], reverse=True)
    return paths[0][1][0]

def geometric_robust_conflict_decision(candidates, context, epsilon=0.1):
    import math
    if not candidates:
        return None
    def _vec(c):
        return (
            float(c.get("score", 0.0)),
            float(c.get("risk", 0.0)),
            float(c.get("novelty", 0.0)),
            float(c.get("feasibility", 1.0)),
        )
    def _dist(a, b):
        return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))
    vecs = [_vec(c) for c in candidates]
    conflicts = []
    for i in range(len(vecs)):
        for j in range(i + 1, len(vecs)):
            d = _dist(vecs[i], vecs[j])
            if d < epsilon:
                conflicts.append((i, j, d))
    if not conflicts:
        return max(candidates, key=lambda c: c.get("score", 0.0))
    conflict_set = set()
    for i, j, _ in conflicts:
        conflict_set.add(i)
        conflict_set.add(j)
    safe = [c for idx, c in enumerate(candidates) if idx not in conflict_set]
    pool = safe if safe else candidates
    return max(pool, key=lambda c: c.get("score", 0.0) - c.get("risk", 0.0) * 0.5)

def evolve_enhanced_decision(decision_candidates, context):
    cf_choice = counterfactual_path_reasoning(decision_candidates, context, depth=3)
    robust_choice = geometric_robust_conflict_decision(decision_candidates, context, epsilon=0.1)
    if cf_choice is None:
        return robust_choice
    if robust_choice is None:
        return cf_choice
    if cf_choice.get("id") == robust_choice.get("id"):
        return cf_choice
    return cf_choice if cf_choice.get("score", 0.0) >= robust_choice.get("score", 0.0) else robust_choice