# Auto-generated code snippet by Emily Self-Modify
# Based on: 多图像基准测试, 语言模型程序控制扩散
# Generated: 2026-12-12T21:10:08.171214

def _multi_image_benchmark_and_diffusion_control(self, papers, repo_state):
    import base64, json, urllib.request, urllib.parse
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity

    def _fetch_image(url):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "evolution-station"})
            with urllib.request.urlopen(req, timeout=15) as r:
                return base64.b64encode(r.read()).decode("utf-8")
        except Exception:
            return None

    def _lm_program_control(prompt, candidates):
        vec = TfidfVectorizer().fit([prompt] + candidates)
        sims = cosine_similarity(vec.transform([prompt]), vec.transform(candidates))[0]
        return candidates[int(sims.argmax())]

    image_urls = []
    for p in papers:
        for key in ("image", "figure", "thumbnail"):
            if isinstance(p, dict) and p.get(key):
                image_urls.append(p[key])
    image_urls = image_urls[:8]

    encoded = [img for img in (_fetch_image(u) for u in image_urls) if img]
    benchmark = {
        "num_images": len(encoded),
        "avg_payload_kb": round(sum(len(e) for e in encoded) / max(len(encoded), 1) / 1024, 2),
        "coverage": round(len(encoded) / max(len(image_urls), 1), 3),
    }

    prompts = [p.get("title", "") for p in papers if isinstance(p, dict) and p.get("title")]
    control = _lm_program_control(
        "select most novel paper for diffusion-guided evolution",
        prompts or ["baseline"],
    )

    diffusion_plan = {
        "guidance": control,
        "steps": min(50, 10 + len(encoded) * 5),
        "conditioning": "multi_image_benchmark" if encoded else "text_only",
    }

    self._last_benchmark = benchmark
    self._last_diffusion_plan = diffusion_plan
    self._last_control = control

    return {
        "benchmark": benchmark,
        "diffusion_plan": diffusion_plan,
        "selected": control,
        "images_b64": encoded[:2],
    }

# 在 evolve() 中插入：
# result = self._multi_image_benchmark_and_diffusion_control(papers, repo_state)