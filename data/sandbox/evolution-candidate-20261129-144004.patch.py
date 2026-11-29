# Auto-generated code snippet by Emily Self-Modify
# Based on: 迁移学习, 自编码器端到端学习
# Generated: 2026-11-29T14:40:04.997196

def _transfer_autoencoder_enhancement(self, papers, repo_context):
    import numpy as np
    from sklearn.neural_network import MLPRegressor
    from sklearn.preprocessing import StandardScaler

    def _featurize(items):
        feats = []
        for it in items:
            text = (it.get("title", "") + " " + it.get("summary", "")).lower()
            vec = np.zeros(64)
            for i, ch in enumerate(text[:512]):
                vec[i % 64] += (ord(ch) % 31) / 31.0
            feats.append(vec)
        return np.array(feats) if feats else np.zeros((1, 64))

    def _autoencoder_embed(X, latent=16):
        scaler = StandardScaler().fit(X)
        Xs = scaler.transform(X)
        enc = MLPRegressor(hidden_layer_sizes=(latent,), max_iter=200, random_state=42)
        enc.fit(Xs, Xs)
        hidden = MLPRegressor(hidden_layer_sizes=(latent,), max_iter=1, warm_start=True)
        return enc, scaler

    try:
        X_papers = _featurize(papers)
        X_repo = _featurize([{"title": repo_context.get("name", ""), "summary": repo_context.get("description", "")}])
        enc, scaler = _autoencoder_embed(X_papers)
        paper_latent = enc.predict(scaler.transform(X_papers))
        repo_latent = enc.predict(scaler.transform(X_repo))
        sims = np.dot(paper_latent, repo_latent.T).ravel() / (
            np.linalg.norm(paper_latent, axis=1) * np.linalg.norm(repo_latent) + 1e-8
        )
        ranked = sorted(zip(papers, sims), key=lambda x: x[1], reverse=True)
        self._transfer_ranked_papers = [p for p, _ in ranked[:5]]
        self._transfer_scores = {p.get("id", str(i)): float(s) for i, (p, s) in enumerate(ranked)}
        return self._transfer_ranked_papers
    except Exception as e:
        self._transfer_ranked_papers = papers[:5]
        self._transfer_scores = {}
        return self._transfer_ranked_papers