# Auto-generated code snippet by Emily Self-Modify
# Based on: 对比学习中的假阴性挖掘, 时间序列基础模型用于非平稳老虎机
# Generated: 2026-12-10T04:45:46.836151

def _mine_hard_negatives_and_adapt_bandit(embeddings, labels, rewards, timestamps,
                                          window=64, top_k=5, lr=0.05):
    import numpy as np
    from collections import deque

    emb = np.asarray(embeddings, dtype=np.float64)
    lab = np.asarray(labels)
    rew = np.asarray(rewards, dtype=np.float64)
    ts = np.asarray(timestamps, dtype=np.float64)
    n = len(emb)
    if n < 4:
        return {"hard_negatives": [], "bandit_weights": None}

    norms = np.linalg.norm(emb, axis=1, keepdims=True) + 1e-12
    unit = emb / norms
    sim = unit @ unit.T
    np.fill_diagonal(sim, -np.inf)

    hard_negs = []
    for i in range(n):
        same = lab == lab[i]
        same[i] = False
        cand = np.where(~same)[0]
        if cand.size == 0:
            continue
        order = cand[np.argsort(-sim[i, cand])][:top_k]
        for j in order:
            if sim[i, j] > 0.85:
                hard_negs.append((int(i), int(j), float(sim[i, j])))

    order_t = np.argsort(ts)
    emb_t, rew_t = unit[order_t], rew[order_t]
    d = emb_t.shape[1]
    w = np.zeros(d)
    b = 0.0
    recent = deque(maxlen=window)
    for t in range(len(emb_t)):
        x = emb_t[t]
        recent.append(x)
        if len(recent) >= 8:
            ctx = np.mean(np.stack(list(recent)[:-1]), axis=0)
            drift = 1.0 - float(np.dot(ctx, x) / (np.linalg.norm(ctx) * np.linalg.norm(x) + 1e-12))
        else:
            drift = 0.0
        pred = float(np.dot(w, x) + b)
        err = pred - rew_t[t]
        w -= lr * (err * x + 1e-4 * w)
        b -= lr * err
        w *= (1.0 - 0.01 * drift)

    return {
        "hard_negatives": hard_negs[:200],
        "bandit_weights": w.tolist(),
        "bandit_bias": float(b),
        "num_hard_negs": len(hard_negs),
    }

# 在 evolve() 中插入：
# _hn = _mine_hard_negatives_and_adapt_bandit(
#     embeddings=perception_state.get("embeddings", []),
#     labels=perception_state.get("labels", []),
#     rewards=decision_state.get("rewards", []),
#     timestamps=perception_state.get("timestamps", []),
# )
# if _hn.get("hard_negatives"):
#     understanding_state["contrastive_hard_negs"] = _hn["hard_negatives"]
# if _hn.get("bandit_weights") is not None:
#     decision_state["nonstationary_bandit"] = {
#         "w": _hn["bandit_weights"], "b": _hn["bandit_bias"]
#     }