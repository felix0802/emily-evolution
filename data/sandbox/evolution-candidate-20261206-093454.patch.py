# Auto-generated code snippet by Emily Self-Modify
# Based on: 时间序列tokenization, 因果基础模型
# Generated: 2026-12-06T09:34:54.255227

def _enhance_with_timeseries_causal_foundation(self, papers, repo_context):
    import numpy as np
    from collections import deque

    def _tokenize_series(series, n_bins=16):
        series = np.asarray(series, dtype=float)
        if series.size == 0:
            return []
        lo, hi = float(np.min(series)), float(np.max(series))
        if hi - lo < 1e-12:
            return [0] * series.size
        edges = np.linspace(lo, hi, n_bins + 1)
        tokens = np.digitize(series, edges[1:-1])
        return tokens.tolist()

    def _causal_score(tokens, max_lag=5):
        if len(tokens) < max_lag + 2:
            return 0.0
        arr = np.asarray(tokens, dtype=float)
        arr = arr - arr.mean()
        denom = np.dot(arr, arr) + 1e-9
        scores = []
        for lag in range(1, min(max_lag, len(arr) - 1) + 1):
            num = np.dot(arr[lag:], arr[:-lag])
            scores.append(abs(num / denom))
        return float(np.mean(scores)) if scores else 0.0

    history = getattr(self, "_evolution_history", deque(maxlen=64))
    history.append({
        "paper_count": len(papers),
        "repo_size": len(repo_context) if repo_context else 0,
        "timestamp": len(history),
    })

    series = [h["paper_count"] for h in history]
    tokens = _tokenize_series(series)
    causal_strength = _causal_score(tokens)

    foundation_prior = 0.0
    if len(tokens) >= 4:
        recent = tokens[-4:]
        foundation_prior = float(np.std(recent)) / (np.mean(np.abs(recent)) + 1e-9)

    self._ts_causal_signal = {
        "tokens": tokens,
        "causal_strength": causal_strength,
        "foundation_prior": foundation_prior,
        "history_len": len(history),
    }

    if causal_strength > 0.5 and foundation_prior > 0.3:
        self._evolution_boost = min(1.5, 1.0 + causal_strength * 0.5)
    else:
        self._evolution_boost = 1.0

    return self._ts_causal_signal