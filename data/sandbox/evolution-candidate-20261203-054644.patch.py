# Auto-generated code snippet by Emily Self-Modify
# Based on: 权重共享的循环/叠加计算, 序列长度压缩
# Generated: 2026-12-03T05:46:44.743694

def _apply_weight_sharing_and_compression(perception_output, understanding_output, config=None):
    import math
    import numpy as np

    cfg = config or {}
    share_ratio = float(cfg.get("share_ratio", 0.5))
    max_seq_len = int(cfg.get("max_seq_len", 128))
    overlap_stride = int(cfg.get("overlap_stride", 64))

    def _to_vec(x):
        if isinstance(x, np.ndarray):
            return x.astype(np.float32).ravel()
        if isinstance(x, (list, tuple)):
            try:
                return np.asarray(x, dtype=np.float32).ravel()
            except Exception:
                return np.asarray([hash(str(i)) % 1000 for i in x], dtype=np.float32)
        if isinstance(x, dict):
            return np.asarray([hash(str(k)) % 1000 for k in x.keys()], dtype=np.float32)
        if isinstance(x, str):
            return np.asarray([ord(c) % 256 for c in x[:max_seq_len]], dtype=np.float32)
        return np.asarray([float(x) if isinstance(x, (int, float)) else 0.0], dtype=np.float32)

    p_vec = _to_vec(perception_output)
    u_vec = _to_vec(understanding_output)

    def _compress(vec):
        if vec.size == 0:
            return vec
        if vec.size <= max_seq_len:
            return vec
        chunks = []
        step = max(1, overlap_stride)
        for start in range(0, vec.size, step):
            seg = vec[start:start + max_seq_len]
            if seg.size == 0:
                break
            chunks.append(seg)
            if start + max_seq_len >= vec.size:
                break
        if not chunks:
            return vec[:max_seq_len]
        min_len = min(c.size for c in chunks)
        stacked = np.stack([c[:min_len] for c in chunks], axis=0)
        return stacked.mean(axis=0)

    p_c = _compress(p_vec)
    u_c = _compress(u_vec)

    def _recurrent_overlay(a, b, steps=3):
        n = min(a.size, b.size)
        if n == 0:
            return np.zeros(0, dtype=np.float32)
        a, b = a[:n], b[:n]
        shared = np.zeros(n, dtype=np.float32)
        h = np.zeros(n, dtype=np.float32)
        for t in range(steps):
            gate = 1.0 / (1.0 + math.exp(-(a + b + h)))
            shared = share_ratio * shared + (1.0 - share_ratio) * (gate * a + (1.0 - gate) * b)
            h = np.tanh(shared + 0.1 * h)
        return h

    fused = _recurrent_overlay(p_c, u_c, steps=int(cfg.get("overlay_steps", 3)))
    norm = float(np.linalg.norm(fused)) or 1.0
    fused = fused / norm

    return {
        "fused_vector": fused.tolist(),
        "perception_compressed_len": int(p_c.size),
        "understanding_compressed_len": int(u_c.size),
        "original_perception_len": int(p_vec.size),
        "original_understanding_len": int(u_vec.size),
        "share_ratio": share_ratio,
        "max_seq_len": max_seq_len,
    }

# 在 evolve() 中插入调用：
# enhanced = _apply_weight_sharing_and_compression(perception_output, understanding_output, config)
# understanding_output = enhanced