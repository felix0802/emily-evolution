# Auto-generated code snippet by Emily Self-Modify
# Based on: Adaptive Top-p KV Cache Eviction (ATP), Quantized KV Cache Error Localization
# Generated: 2026-12-24T08:24:54.294614

def adaptive_kv_cache_eviction(kv_cache, attention_scores, top_p=0.9, error_threshold=0.05):
    import numpy as np
    if not kv_cache or not attention_scores:
        return kv_cache
    scores = np.asarray(attention_scores, dtype=np.float64)
    probs = np.exp(scores - np.max(scores))
    probs /= np.sum(probs)
    sorted_idx = np.argsort(probs)[::-1]
    cumsum = np.cumsum(probs[sorted_idx])
    keep_n = int(np.searchsorted(cumsum, top_p) + 1)
    keep_n = max(1, min(keep_n, len(kv_cache)))
    kept_indices = sorted_idx[:keep_n]
    evicted_indices = sorted_idx[keep_n:]
    quant_error = 0.0
    if len(evicted_indices) > 0:
        evicted_mass = float(np.sum(probs[evicted_indices]))
        quant_error = evicted_mass * (1.0 - top_p)
    if quant_error > error_threshold:
        extra = int(np.ceil((quant_error - error_threshold) * len(kv_cache)))
        keep_n = min(len(kv_cache), keep_n + extra)
        kept_indices = sorted_idx[:keep_n]
    new_cache = [kv_cache[i] for i in kept_indices]
    return new_cache

def evolve():
    kv_cache = globals().get("kv_cache", [])
    attention_scores = globals().get("attention_scores", [])
    if kv_cache and attention_scores:
        globals()["kv_cache"] = adaptive_kv_cache_eviction(
            kv_cache, attention_scores, top_p=0.9, error_threshold=0.05
        )