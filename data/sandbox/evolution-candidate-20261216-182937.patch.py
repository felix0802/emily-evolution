# Auto-generated code snippet by Emily Self-Modify
# Based on: 低秩 KV 缓存压缩（LowRAM）, Kronecker 积结构化注意力分解
# Generated: 2026-12-16T18:29:37.533800

def _lowrank_kv_compress(kv_cache, rank=16, seed=42):
    import numpy as np
    rng = np.random.default_rng(seed)
    compressed = {}
    for layer, (k, v) in kv_cache.items():
        k = np.asarray(k, dtype=np.float32)
        v = np.asarray(v, dtype=np.float32)
        d = k.shape[-1]
        r = min(rank, d)
        proj = rng.standard_normal((d, r)).astype(np.float32) / np.sqrt(r)
        k_low = k @ proj
        v_low = v @ proj
        compressed[layer] = {
            "k_low": k_low,
            "v_low": v_low,
            "proj": proj,
            "orig_shape": k.shape,
            "rank": r,
        }
    return compressed


def _kronecker_attention_scores(q, k_low, proj, block=8):
    import numpy as np
    q = np.asarray(q, dtype=np.float32)
    k_low = np.asarray(k_low, dtype=np.float32)
    proj = np.asarray(proj, dtype=np.float32)
    d = q.shape[-1]
    b = min(block, d)
    if d % b != 0:
        pad = b - (d % b)
        q = np.pad(q, ((0, 0), (0, pad)))
        proj = np.pad(proj, ((0, pad), (0, 0)))
        d = q.shape[-1]
    n_blocks = d // b
    q_blocks = q.reshape(q.shape[0], n_blocks, b)
    p_blocks = proj.reshape(n_blocks, b, -1)
    scores = np.zeros((q.shape[0], k_low.shape[0]), dtype=np.float32)
    for i in range(n_blocks):
        qb = q_blocks[:, i, :]
        pb = p_blocks[i]
        scores += (qb @ pb) @ k_low.T
    return scores / np.sqrt(d)


def _evolve_with_lowram_kronecker(state, kv_cache, rank=16, block=8):
    compressed = _lowrank_kv_compress(kv_cache, rank=rank)
    q = state.get("query_embedding")
    if q is None:
        return {"compressed": compressed, "scores": None}
    scores = {}
    for layer, item in compressed.items():
        scores[layer] = _kronecker_attention_scores(
            q, item["k_low"], item["proj"], block=block
        )
    state["lowram_kv"] = compressed
    state["kronecker_scores"] = scores
    return {"compressed": compressed, "scores": scores}


# 在 evolve() 中插入：
# result = _evolve_with_lowram_kronecker(state, kv_cache, rank=16, block=8)