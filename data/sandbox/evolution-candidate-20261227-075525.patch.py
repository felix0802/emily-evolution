# Auto-generated code snippet by Emily Self-Modify
# Based on: NumericBridge, 生成式不确定性建模
# Generated: 2026-12-27T07:55:25.087559

def numeric_bridge_uncertainty_evolve(state, papers, llm_client):
    import math, statistics
    def _to_vec(x):
        if isinstance(x, (int, float)):
            return [float(x)]
        if isinstance(x, (list, tuple)):
            out = []
            for v in x:
                out.extend(_to_vec(v))
            return out
        if isinstance(x, dict):
            out = []
            for k in sorted(x.keys()):
                out.extend(_to_vec(x[k]))
            return out
        return [0.0]

    def _bridge(a, b):
        va, vb = _to_vec(a), _to_vec(b)
        n = max(len(va), len(vb))
        va += [0.0] * (n - len(va))
        vb += [0.0] * (n - len(vb))
        num = sum(x * y for x, y in zip(va, vb))
        den = math.sqrt(sum(x * x for x in va)) * math.sqrt(sum(y * y for y in vb)) + 1e-9
        return num / den

    def _uncertainty(samples):
        if not samples:
            return 1.0
        vals = [float(s) for s in samples if isinstance(s, (int, float))]
        if len(vals) < 2:
            return 0.5
        mean = statistics.fmean(vals)
        var = statistics.pvariance(vals)
        return min(1.0, math.sqrt(var) / (abs(mean) + 1e-6))

    def _sample_llm(prompt, k=3):
        outs = []
        for _ in range(k):
            try:
                r = llm_client(prompt, temperature=0.7)
                outs.append(r)
            except Exception:
                outs.append(None)
        return outs

    bridge_scores = []
    for p in papers or []:
        title = p.get("title", "") if isinstance(p, dict) else str(p)
        abstract = p.get("summary", "") if isinstance(p, dict) else ""
        bridge_scores.append(_bridge(title, abstract))

    prompt = "Evaluate novelty and feasibility of these papers: " + str([p.get("title", "") for p in (papers or []) if isinstance(p, dict)])
    samples = _sample_llm(prompt, k=3)
    numeric_samples = []
    for s in samples:
        if isinstance(s, (int, float)):
            numeric_samples.append(s)
        elif isinstance(s, str):
            for tok in s.replace(",", " ").split():
                try:
                    numeric_samples.append(float(tok))
                except Exception:
                    pass

    uncertainty = _uncertainty(numeric_samples)
    bridge_mean = statistics.fmean(bridge_scores) if bridge_scores else 0.0
    confidence = max(0.0, min(1.0, bridge_mean * (1.0 - uncertainty)))

    state["numeric_bridge"] = {
        "bridge_mean": bridge_mean,
        "uncertainty": uncertainty,
        "confidence": confidence,
        "n_papers": len(papers or []),
    }
    return state