# Auto-generated code snippet by Emily Self-Modify
# Based on: 多图像视觉中心基准, 点轨迹视频运动编辑
# Generated: 2026-12-12T04:39:42.458175

def _enhance_multimodal_motion_editing(self, papers: list) -> dict:
    import re
    import numpy as np
    from sklearn.cluster import KMeans

    def _extract_visual_centers(text: str) -> list:
        tokens = re.findall(r"[A-Za-z][A-Za-z0-9_\-]{2,}", text.lower())
        if not tokens:
            return []
        vecs = np.array([[hash(t) % 997 / 997.0, len(t) / 50.0] for t in tokens])
        k = max(1, min(3, len(tokens) // 5))
        try:
            km = KMeans(n_clusters=k, n_init=3, random_state=0).fit(vecs)
            return [{"center": c.tolist(), "size": int((km.labels_ == i).sum())}
                    for i, c in enumerate(km.cluster_centers_)]
        except Exception:
            return []

    def _extract_trajectories(text: str) -> list:
        pts = re.findall(r"\((\d+(?:\.\d+)?),\s*(\d+(?:\.\d+)?)\)", text)
        traj = [{"x": float(a), "y": float(b)} for a, b in pts]
        if len(traj) < 2:
            return []
        deltas = [{"dx": traj[i+1]["x"] - traj[i]["x"],
                   "dy": traj[i+1]["y"] - traj[i]["y"]} for i in range(len(traj)-1)]
        return [{"points": traj, "deltas": deltas, "length": len(traj)}]

    enriched = []
    for p in papers:
        abstract = p.get("abstract", "") or p.get("summary", "")
        title = p.get("title", "")
        blob = f"{title} {abstract}"
        centers = _extract_visual_centers(blob)
        trajs = _extract_trajectories(blob)
        score = 0.0
        if centers:
            score += 0.4 * min(1.0, sum(c["size"] for c in centers) / 20.0)
        if trajs:
            score += 0.6 * min(1.0, max(t["length"] for t in trajs) / 10.0)
        enriched.append({
            "paper": p,
            "visual_centers": centers,
            "trajectories": trajs,
            "motion_edit_score": round(score, 4),
        })

    enriched.sort(key=lambda x: x["motion_edit_score"], reverse=True)
    self._last_motion_edit = enriched[:5]
    return {
        "count": len(enriched),
        "top_score": enriched[0]["motion_edit_score"] if enriched else 0.0,
        "top_papers": [e["paper"].get("title", "") for e in enriched[:3]],
    }

# 在 evolve() 中插入：
# self._enhance_multimodal_motion_editing(papers)