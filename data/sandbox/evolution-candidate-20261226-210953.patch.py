# Auto-generated code snippet by Emily Self-Modify
# Based on: Training-Free Scene Editing, Controlled Comparison of WAM and VLA
# Generated: 2026-12-26T21:09:53.615034

def enhance_scene_editing_and_comparison(state, papers, repo_files):
    import re, json, urllib.request, base64

    def fetch_arxiv_abstract(arxiv_id):
        url = f"http://export.arxiv.org/api/query?id_list={arxiv_id}"
        try:
            with urllib.request.urlopen(url, timeout=10) as r:
                xml = r.read().decode("utf-8", errors="ignore")
            m = re.search(r"<summary>(.*?)</summary>", xml, re.S)
            return re.sub(r"\s+", " ", m.group(1)).strip() if m else ""
        except Exception:
            return ""

    def score_editability(abstract):
        kw = ["scene editing", "training-free", "diffusion", "3d", "gaussian", "nerf", "video"]
        return sum(1 for k in kw if k in abstract.lower())

    def score_comparison(abstract):
        kw = ["world model", "wam", "vla", "vision-language-action", "controlled comparison", "benchmark"]
        return sum(1 for k in kw if k in abstract.lower())

    enriched = []
    for p in papers:
        aid = p.get("arxiv_id") or p.get("id", "").split("/")[-1]
        abstract = p.get("abstract") or fetch_arxiv_abstract(aid)
        p["abstract"] = abstract
        p["edit_score"] = score_editability(abstract)
        p["compare_score"] = score_comparison(abstract)
        enriched.append(p)

    state.setdefault("scene_editing_candidates", [])
    state.setdefault("wam_vla_comparison_candidates", [])
    for p in enriched:
        if p["edit_score"] >= 2:
            state["scene_editing_candidates"].append({
                "id": p.get("arxiv_id") or p.get("id"),
                "title": p.get("title", ""),
                "score": p["edit_score"],
            })
        if p["compare_score"] >= 2:
            state["wam_vla_comparison_candidates"].append({
                "id": p.get("arxiv_id") or p.get("id"),
                "title": p.get("title", ""),
                "score": p["compare_score"],
            })

    state["scene_editing_candidates"] = sorted(
        state["scene_editing_candidates"], key=lambda x: -x["score"]
    )[:10]
    state["wam_vla_comparison_candidates"] = sorted(
        state["wam_vla_comparison_candidates"], key=lambda x: -x["score"]
    )[:10]

    state["enhancement_summary"] = {
        "scene_editing_top": state["scene_editing_candidates"][:3],
        "wam_vla_top": state["wam_vla_comparison_candidates"][:3],
        "total_papers_scanned": len(enriched),
    }
    return state