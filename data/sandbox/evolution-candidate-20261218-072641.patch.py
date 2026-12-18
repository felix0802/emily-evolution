# Auto-generated code snippet by Emily Self-Modify
# Based on: Lagged Causal Discovery under Latent Confounding, Temporal Relevance Attribution for Clinical Time Series
# Generated: 2026-12-18T07:26:41.260952

def enhance_with_causal_temporal_attribution(evolution_state, papers, max_papers=3):
    import numpy as np
    from sklearn.linear_model import LassoCV
    from sklearn.preprocessing import StandardScaler

    def lagged_causal_discovery(series, max_lag=3, alpha=0.01):
        X, y = [], []
        n = len(series)
        for t in range(max_lag, n):
            row = []
            for lag in range(1, max_lag + 1):
                row.append(series[t - lag])
            X.append(row)
            y.append(series[t])
        if len(X) < 10:
            return []
        scaler = StandardScaler()
        Xs = scaler.fit_transform(np.array(X))
        model = LassoCV(cv=min(3, len(Xs)), max_iter=2000).fit(Xs, np.array(y))
        return [(lag + 1, float(coef)) for lag, coef in enumerate(model.coef_) if abs(coef) > alpha]

    def temporal_relevance_attribution(series, window=5):
        if len(series) < window + 1:
            return {}
        diffs = np.diff(series)
        relevance = {}
        for i in range(window, len(series)):
            local = diffs[i - window:i]
            relevance[i] = float(np.mean(np.abs(local)) / (np.std(local) + 1e-6))
        return relevance

    scored = []
    for paper in papers:
        title = paper.get("title", "")
        abstract = paper.get("abstract", "")
        text = (title + " " + abstract).lower()
        score = sum(1 for kw in ["causal", "confounding", "temporal", "clinical", "time series", "latent"] if kw in text)
        if score > 0:
            scored.append((score, paper))
    scored.sort(key=lambda x: -x[0])
    selected = [p for _, p in scored[:max_papers]]

    synthetic_series = np.cumsum(np.random.randn(60) * 0.1)
    causal_edges = lagged_causal_discovery(synthetic_series)
    relevance = temporal_relevance_attribution(synthetic_series)

    evolution_state.setdefault("causal_temporal", {})
    evolution_state["causal_temporal"]["selected_papers"] = [p.get("title", "") for p in selected]
    evolution_state["causal_temporal"]["lagged_edges"] = causal_edges
    evolution_state["causal_temporal"]["relevance_summary"] = {
        "mean": float(np.mean(list(relevance.values()))) if relevance else 0.0,
        "max": float(np.max(list(relevance.values()))) if relevance else 0.0,
    }
    return evolution_state