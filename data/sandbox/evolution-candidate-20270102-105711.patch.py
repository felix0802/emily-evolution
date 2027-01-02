# Auto-generated code snippet by Emily Self-Modify
# Based on: 混合线性注意力与循环状态, 混合精度 KV 缓存量化, 输出感知排序与查询感知静态分配
# Generated: 2027-01-02T10:57:11.846510

def _hybrid_attention_state(queries, keys, values, state, alpha=0.7, beta=0.3):
    import math
    if not queries or not keys:
        return state, []
    dim = len(queries[0])
    scale = 1.0 / math.sqrt(dim)
    linear_scores = []
    for q in queries:
        acc = 0.0
        for k in keys:
            acc += sum(qi * ki for qi, ki in zip(q, k)) * scale
        linear_scores.append(acc)
    max_s = max(linear_scores) if linear_scores else 0.0
    exps = [math.exp(s - max_s) for s in linear_scores]
    total = sum(exps) or 1.0
    attn = [e / total for e in exps]
    out = []
    for i, a in enumerate(attn):
        v = values[i] if i < len(values) else [0.0] * dim
        out.append([a * vi for vi in v])
    new_state = []
    for j in range(dim):
        prev = state[j] if j < len(state) else 0.0
        cur = sum(o[j] for o in out) if out else 0.0
        new_state.append(alpha * prev + beta * cur)
    return new_state, out


def _quantize_kv_cache(kv_cache, bits=8):
    if not kv_cache:
        return kv_cache, 1.0
    flat = [abs(x) for pair in kv_cache for x in pair]
    max_val = max(flat) if flat else 1.0
    levels = (1 << bits) - 1
    scale = max_val / levels if max_val else 1.0
    quantized = []
    for pair in kv_cache:
        qpair = []
        for x in pair:
            q = int(round(x / scale)) if scale else 0
            q = max(-levels, min(levels, q))
            qpair.append(q * scale)
        quantized.append(qpair)
    return quantized, scale


def _output_aware_rank(candidates, query_weights=None):
    if not candidates:
        return []
    scored = []
    for idx, cand in enumerate(candidates):
        text = cand if isinstance(cand, str) else str(cand)
        length_score = min(len(text), 2000) / 2000.0
        qw = query_weights[idx] if query_weights and idx < len(query_weights) else 1.0
        scored.append((qw * (0.6 + 0.4 * length_score), idx, cand))
    scored.sort(key=lambda t: t[0], reverse=True)
    return [c for _, _, c in scored]


def _static_query_alloc(queries, budget=64):
    if not queries:
        return []
    n = len(queries)
    per = max(1, budget // n)
    alloc = []
    for i, q in enumerate(queries):
        weight = 1.0 + (len(str(q)) % 7) / 7.0
        alloc.append(max(1, int(per * weight)))
    return alloc


def evolve_with_hybrid_tech(queries, keys, values, kv_cache, candidates, state=None):
    state = state or []
    state, _ = _hybrid_attention_state(queries, keys, values, state)
    kv_cache, _ = _quantize_kv_cache(kv_cache, bits=8)
    alloc = _static_query_alloc(queries, budget=64)
    ranked = _output_aware_rank(candidates, query_weights=alloc)
    return {"state": state, "kv_cache": kv_cache, "ranked": ranked, "alloc": alloc}