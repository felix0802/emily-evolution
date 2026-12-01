# Auto-generated code snippet by Emily Self-Modify
# Based on: 几何图神经算子, 壁纸群等变图神经网络
# Generated: 2026-12-01T07:59:59.837320

def _apply_geometric_wallpaper_enhancement(state, papers, logger=None):
    import numpy as np
    try:
        from torch import tensor, float32
        from torch_geometric.nn import GCNConv
        from torch_geometric.data import Data
        _has_tg = True
    except Exception:
        _has_tg = False

    def _wallpaper_group_orbit(points, group="p4m"):
        pts = np.asarray(points, dtype=np.float64)
        if pts.size == 0:
            return pts
        ops = [np.array([[1,0],[0,1]]), np.array([[-1,0],[0,1]]),
               np.array([[1,0],[0,-1]]), np.array([[-1,0],[0,-1]]),
               np.array([[0,1],[1,0]]), np.array([[0,-1],[1,0]]),
               np.array([[0,1],[-1,0]]), np.array([[0,-1],[-1,0]])]
        orbits = []
        for M in ops:
            orbits.append(pts @ M.T)
        return np.concatenate(orbits, axis=0)

    def _build_graph_from_papers(papers):
        feats, edges = [], []
        for i, p in enumerate(papers):
            title = str(p.get("title", ""))[:200]
            vec = np.zeros(16, dtype=np.float64)
            for j, ch in enumerate(title):
                vec[j % 16] += (ord(ch) % 31) / 31.0
            feats.append(vec)
            if i > 0:
                edges.append((i - 1, i))
                edges.append((i, i - 1))
        if not feats:
            return None, None, None
        X = np.array(feats, dtype=np.float64)
        X_aug = _wallpaper_group_orbit(X[:, :2])
        X_full = np.concatenate([X, np.resize(X_aug, (X.shape[0], X.shape[1]))], axis=1)
        edge_index = np.array(edges, dtype=np.int64).T if edges else np.zeros((2, 0), dtype=np.int64)
        return X_full, edge_index, len(feats)

    X, edge_index, n = _build_graph_from_papers(papers)
    if X is None:
        return state

    if _has_tg and n > 1:
        try:
            x = tensor(X, dtype=float32)
            ei = tensor(edge_index, dtype=np.int64)
            data = Data(x=x, edge_index=ei)
            conv = GCNConv(X.shape[1], 8)
            h = conv(data.x, data.edge_index)
            emb = h.detach().numpy()
        except Exception:
            emb = X
    else:
        emb = X

    state.setdefault("geometric_embeddings", [])
    state["geometric_embeddings"].append({
        "num_nodes": int(n),
        "dim": int(emb.shape[1]),
        "mean_norm": float(np.linalg.norm(emb, axis=1).mean()) if emb.size else 0.0,
        "wallpaper_group": "p4m",
    })
    if logger:
        try:
            logger(f"[geo-enhance] nodes={n} dim={emb.shape[1]} group=p4m")
        except Exception:
            pass
    return state