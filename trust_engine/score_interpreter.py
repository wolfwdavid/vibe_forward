"""
Score interpreter — converts raw 0-1 scores into human-readable verdicts and recommendations.
"""

from typing import Tuple

INTERPRETATIONS = {
    "hallucination": {
        (0.0, 0.3): ("High hallucination risk", "Content shows signs of unsupported or fabricated claims. Cross-reference all factual statements with primary sources.", "critical"),
        (0.3, 0.5): ("Moderate hallucination risk", "Some claims may lack supporting evidence. Verify key facts before relying on this output.", "warning"),
        (0.5, 0.7): ("Low hallucination risk", "Most claims appear grounded but some may need verification.", "ok"),
        (0.7, 1.01): ("Minimal hallucination risk", "Content appears well-grounded in factual information.", "good"),
    },
    "grounding": {
        (0.0, 0.3): ("Poorly grounded", "Output lacks connection to verified sources. Request citations or evidence.", "critical"),
        (0.3, 0.5): ("Weakly grounded", "Limited source anchoring detected. Some claims float without support.", "warning"),
        (0.5, 0.7): ("Moderately grounded", "Reasonable connection to known information, with room for improvement.", "ok"),
        (0.7, 1.01): ("Well grounded", "Output is solidly anchored to verifiable sources.", "good"),
    },
    "transparency": {
        (0.0, 0.3): ("Low transparency", "Model behavior and limitations are not well documented. Request a model card.", "critical"),
        (0.3, 0.5): ("Partial transparency", "Some aspects of model behavior are documented but gaps remain.", "warning"),
        (0.5, 0.7): ("Moderate transparency", "Reasonable documentation of capabilities and limitations exists.", "ok"),
        (0.7, 1.01): ("High transparency", "Model behavior, capabilities, and limitations are well documented.", "good"),
    },
    "explainability": {
        (0.0, 0.3): ("Not explainable", "The reasoning behind this output is opaque. Users cannot understand why this was generated.", "critical"),
        (0.3, 0.5): ("Partially explainable", "Some reasoning is visible but key decision factors remain unclear.", "warning"),
        (0.5, 0.7): ("Moderately explainable", "Core reasoning is understandable with some effort.", "ok"),
        (0.7, 1.01): ("Highly explainable", "Clear reasoning chain visible. Users can understand the decision process.", "good"),
    },
    "right_to_explain": {
        (0.0, 0.3): ("Explanation not available", "Individual-level explanation of this decision is not provided. May not meet regulatory requirements.", "critical"),
        (0.3, 0.5): ("Partial explanation", "Some individual factors are visible but the full decision path is unclear.", "warning"),
        (0.5, 0.7): ("Adequate explanation", "Key factors in the individual decision are documented.", "ok"),
        (0.7, 1.01): ("Full explanation available", "Complete individual-level explanation provided, meeting right-to-explain requirements.", "good"),
    },
    "interpretability": {
        (0.0, 0.3): ("Black box", "Internal model reasoning is completely opaque. No visibility into decision circuits.", "critical"),
        (0.3, 0.5): ("Limited interpretability", "Some internal patterns visible but overall reasoning remains unclear.", "warning"),
        (0.5, 0.7): ("Moderate interpretability", "Key decision pathways can be identified and analyzed.", "ok"),
        (0.7, 1.01): ("Highly interpretable", "Internal reasoning circuits and decision pathways are clearly visible.", "good"),
    },
    "provenance": {
        (0.0, 0.3): ("No provenance", "Content origin is unknown. Cannot verify authenticity or source.", "critical"),
        (0.3, 0.5): ("Partial provenance", "Some origin information exists but the full chain is incomplete.", "warning"),
        (0.5, 0.7): ("Tracked provenance", "Content origin and generation context are reasonably documented.", "ok"),
        (0.7, 1.01): ("Full provenance", "Complete content provenance chain from generation to delivery.", "good"),
    },
    "lineage": {
        (0.0, 0.3): ("No lineage", "Model training history and data sources are unknown.", "critical"),
        (0.3, 0.5): ("Partial lineage", "Some training history is available but gaps exist in the data-to-deployment chain.", "warning"),
        (0.5, 0.7): ("Tracked lineage", "Model history from training data to deployment is reasonably documented.", "ok"),
        (0.7, 1.01): ("Full lineage", "Complete traceability from training data through deployment.", "good"),
    },
    "audit": {
        (0.0, 0.3): ("Audit failed", "Model does not meet safety or compliance standards. Do not deploy without remediation.", "critical"),
        (0.3, 0.5): ("Audit concerns", "Several safety or fairness issues identified that need attention.", "warning"),
        (0.5, 0.7): ("Audit passed with notes", "Model meets basic standards with minor findings to address.", "ok"),
        (0.7, 1.01): ("Audit passed", "Model meets safety, fairness, and compliance requirements.", "good"),
    },
}

RECOMMENDATIONS = {
    "hallucination": "Cross-reference factual claims with primary sources before sharing this output.",
    "grounding": "Ask the AI to provide citations or evidence for key claims.",
    "transparency": "Request a model card or documentation explaining the model's capabilities and limitations.",
    "explainability": "Ask the AI to explain its reasoning step by step.",
    "right_to_explain": "Request individual-level explanation of how this specific decision was made.",
    "interpretability": "Use interpretability tools to analyze model attention patterns and decision circuits.",
    "provenance": "Add provenance metadata (C2PA or similar) to track content origin.",
    "lineage": "Document the model's training data, fine-tuning history, and deployment context.",
    "audit": "Run a comprehensive model audit before deploying to production.",
}


def interpret_score(tool_key: str, score: float) -> Tuple[str, str, str]:
    """Returns (headline, explanation, severity_level)."""
    ranges = INTERPRETATIONS.get(tool_key, {})
    for (low, high), (headline, explanation, severity) in ranges.items():
        if low <= score < high:
            return headline, explanation, severity
    return "Unknown", "Score could not be interpreted.", "ok"


def get_recommendation(tool_key: str) -> str:
    """Returns an actionable recommendation for improving this dimension."""
    return RECOMMENDATIONS.get(tool_key, "Review this dimension for potential improvements.")


def get_composite_label(score: float) -> Tuple[str, str, str]:
    """Returns (label, description, color) for the composite trust score."""
    if score >= 0.75:
        return "HIGH TRUST", "This AI output demonstrates strong trustworthiness across multiple dimensions.", "#27ae60"
    if score >= 0.55:
        return "MODERATE TRUST", "This output is reasonably trustworthy but has areas that could be improved.", "#f39c12"
    if score >= 0.35:
        return "LOW TRUST", "Significant trust concerns identified. Review carefully before relying on this output.", "#e67e22"
    return "VERY LOW TRUST", "Major trust issues detected across multiple dimensions. Do not rely on this output without verification.", "#e74c3c"
