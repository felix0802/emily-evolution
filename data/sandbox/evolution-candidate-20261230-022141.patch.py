# Auto-generated code snippet by Emily Self-Modify
# Based on: EP2D信道预测, 预测编码
# Generated: 2026-12-30T02:21:41.894690

def _ep2d_predictive_evolve(evolve_fn, state, papers, horizon=3):
    import numpy as np
    from collections import deque

    hist = deque(maxlen=16)
    for p in papers[-16:]:
        v = p.get("score", 0.0) if isinstance(p, dict) else float(p)
        hist.append(float(v))
    if len(hist) < 4:
        return evolve_fn(state, papers)

    x = np.array(hist, dtype=float)
    x = (x - x.mean()) / (x.std() + 1e-8)

    def _ep2d_forecast(seq, h):
        n = len(seq)
        if n < 3:
            return np.repeat(seq[-1], h)
        t = np.arange(n, dtype=float)
        A = np.vstack([t, np.ones_like(t)]).T
        coef, *_ = np.linalg.lstsq(A, seq, rcond=None)
        trend = coef[0] * np.arange(n, n + h) + coef[1]
        resid = seq - (coef[0] * t + coef[1])
        rstd = resid.std() + 1e-8
        phase = np.sin(np.linspace(0, np.pi, n))
        corr = np.corrcoef(seq, phase)[0, 1] if n > 2 else 0.0
        corr = 0.0 if np.isnan(corr) else corr
        osc = corr * rstd * np.sin(np.linspace(np.pi, 2 * np.pi, h))
        return trend + osc

    pred = _ep2d_forecast(x, horizon)
    pred_raw = pred * (np.array(hist).std() + 1e-8) + np.array(hist).mean()

    residual = float(np.abs(x[-1] - pred[0]))
    confidence = float(np.clip(1.0 - residual / (np.abs(x).mean() + 1e-8), 0.0, 1.0))

    state = dict(state) if isinstance(state, dict) else {"state": state}
    state["ep2d_forecast"] = pred_raw.tolist()
    state["ep2d_confidence"] = confidence
    state["ep2d_horizon"] = horizon

    if confidence < 0.35:
        state["ep2d_mode"] = "explore"
        papers = papers[: max(1, len(papers) // 2)]
    else:
        state["ep2d_mode"] = "exploit"
        target = float(pred_raw[0])
        papers = sorted(
            papers,
            key=lambda p: abs((p.get("score", 0.0) if isinstance(p, dict) else float(p)) - target),
        )

    return evolve_fn(state, papers)