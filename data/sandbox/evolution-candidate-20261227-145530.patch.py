# Auto-generated code snippet by Emily Self-Modify
# Based on: 预测编码（Predictive Coding）, LLM 智能体自动研究（AutoIR）
# Generated: 2026-12-27T14:55:30.503838

def predictive_coding_enhance(perception_buffer, llm_agent, threshold=0.15):
    import numpy as np
    if not perception_buffer:
        return {"prediction_error": 0.0, "surprise": 0.0, "focus": None}
    obs = np.asarray(perception_buffer, dtype=float)
    if obs.ndim == 1:
        obs = obs.reshape(1, -1)
    pred = np.mean(obs[:-1], axis=0) if obs.shape[0] > 1 else obs[0]
    actual = obs[-1]
    error = actual - pred
    pred_error = float(np.linalg.norm(error) / (np.linalg.norm(actual) + 1e-8))
    surprise = float(np.mean(np.abs(error)))
    focus = None
    if pred_error > threshold:
        prompt = (
            "Predictive coding agent: prediction error %.3f, surprise %.3f. "
            "Suggest one concrete research direction to reduce this error."
            % (pred_error, surprise)
        )
        try:
            focus = llm_agent(prompt)
        except Exception:
            focus = None
    return {
        "prediction_error": pred_error,
        "surprise": surprise,
        "focus": focus,
        "precision_weight": float(1.0 / (1.0 + pred_error)),
    }

# 在 evolve() 中插入：
# pc_signal = predictive_coding_enhance(perception_buffer, llm_agent)
# if pc_signal["focus"]:
#     decision_context["auto_research_focus"] = pc_signal["focus"]
# decision_context["precision_weight"] = pc_signal["precision_weight"]