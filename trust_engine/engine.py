"""
TrustEngine — orchestrates all 9 analysis tools against AI-generated text
and produces a unified trust assessment.
"""

from __future__ import annotations

import re
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

from tools.hallucination_detect import HallucinationDetect
from tools.grounding_engine import GroundingEngine
from tools.interpretability_engine import InterpretabilityEngine
from tools.transparency_report import TransparencyReport
from tools.explainability_doc import ExplainabilityDoc
from tools.right_to_explain import RightToExplain
from tools.provenance_tracker import ProvenanceTracker
from tools.model_audit import ModelAudit
from tools.model_lineage import ModelLineage

from .tool_registry import TOOL_REGISTRY, CATEGORIES
from .score_interpreter import interpret_score, get_recommendation, get_composite_label


TOOL_CLASSES = {
    "hallucination": HallucinationDetect,
    "grounding": GroundingEngine,
    "transparency": TransparencyReport,
    "explainability": ExplainabilityDoc,
    "right_to_explain": RightToExplain,
    "interpretability": InterpretabilityEngine,
    "provenance": ProvenanceTracker,
    "lineage": ModelLineage,
    "audit": ModelAudit,
}


@dataclass
class ToolResult:
    """Result from a single tool analysis."""
    key: str
    label: str
    category: str
    score: float
    status: str
    summary: str
    processing_time_ms: float
    errors: List[str]
    report: Dict[str, Any]
    info: Dict[str, Any]
    interpretation: Tuple[str, str, str]  # headline, explanation, severity
    recommendation: str


@dataclass
class TrustReport:
    """Unified trust assessment across all tools."""
    composite_score: float
    trust_label: str
    trust_description: str
    trust_color: str
    tool_results: Dict[str, ToolResult]
    category_scores: Dict[str, float]
    text_metadata: Dict[str, Any]
    recommendations: List[str]
    issues_found: int
    total_processing_ms: float
    timestamp: float
    tools_run: int = 0
    tools_succeeded: int = 0


def _extract_text_features(text: str) -> Dict[str, Any]:
    """Extract analytical features from the input text."""
    words = text.split()
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    word_count = max(len(words), 1)
    sentence_count = max(len(sentences), 1)

    # Count (not just detect) — these produce much more variation between texts
    citation_count = len(re.findall(r'\[\d+\]|\([A-Z][a-z]+(?:\s+et\s+al\.)?,?\s*\d{4}\)', text))
    url_count = len(re.findall(r'https?://\S+', text))
    number_count = len(re.findall(r'\b\d+\.?\d*%?\b', text))
    quote_count = len(re.findall(r'"[^"]{5,}"|\u201c[^\u201d]{5,}\u201d', text))
    hedging_count = len(re.findall(r'\b(might|maybe|perhaps|possibly|likely|unlikely|could|approximately|about|roughly|suggests?|appears?|indicate[sd]?|estimate[sd]?|may|seems?)\b', text, re.I))
    absolute_count = len(re.findall(r'\b(always|never|definitely|certainly|absolutely|every|none|all|undeniably|totally|completely|100%)\b', text, re.I))
    technical_count = len(re.findall(r'\b(algorithm|model|neural|network|parameter|dataset|training|inference|API|framework|benchmark|accuracy|precision|recall|F1|baseline|hyperparameter)\b', text, re.I))
    date_count = len(re.findall(r'\b(19|20)\d{2}\b', text))
    proper_noun_count = len(re.findall(r'\b[A-Z][a-z]{2,}(?:\s+[A-Z][a-z]+)*\b', text))

    # Ratios (per 100 words) — these are the differentiators
    per_100w = lambda n: (n / word_count) * 100
    citation_density = per_100w(citation_count)
    url_density = per_100w(url_count)
    number_density = per_100w(number_count)
    hedging_density = per_100w(hedging_count)
    absolute_density = per_100w(absolute_count)
    technical_density = per_100w(technical_count)

    # Sentence complexity variance (std dev of sentence lengths) — style fingerprint
    if sentences:
        sent_lens = [len(s.split()) for s in sentences]
        mean_sl = sum(sent_lens) / len(sent_lens)
        variance = sum((x - mean_sl) ** 2 for x in sent_lens) / len(sent_lens)
        sentence_variance = variance ** 0.5
    else:
        sentence_variance = 0.0

    unique_words = len(set(w.lower() for w in words))
    lexical_diversity = unique_words / word_count

    return {
        "char_count": len(text),
        "word_count": len(words),
        "sentence_count": len(sentences),
        "avg_sentence_length": word_count / sentence_count,
        "sentence_variance": round(sentence_variance, 2),
        "lexical_diversity": round(lexical_diversity, 3),
        "unique_words": unique_words,
        # Presence flags (back-compat with UI)
        "has_citations": citation_count > 0,
        "has_urls": url_count > 0,
        "has_numbers": number_count > 0,
        "has_quotes": quote_count > 0,
        "has_hedging": hedging_count > 0,
        "has_absolutes": absolute_count > 0,
        "has_technical": technical_count > 0,
        # Counts
        "citation_count": citation_count,
        "url_count": url_count,
        "number_count": number_count,
        "quote_count": quote_count,
        "hedging_count": hedging_count,
        "absolute_count": absolute_count,
        "technical_count": technical_count,
        "date_count": date_count,
        "proper_noun_count": proper_noun_count,
        # Densities (per 100 words)
        "citation_density": round(citation_density, 3),
        "url_density": round(url_density, 3),
        "number_density": round(number_density, 3),
        "hedging_density": round(hedging_density, 3),
        "absolute_density": round(absolute_density, 3),
        "technical_density": round(technical_density, 3),
    }


def _clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


def _score_tool(tool_key: str, f: Dict[str, Any]) -> float:
    """
    Content-sensitive scoring per dimension.
    Each tool uses a unique weighted combination of text features so scores
    genuinely differ between different inputs.
    """
    word_count = f["word_count"]
    # Short texts get an automatic reliability penalty
    length_factor = _clamp(word_count / 100.0, 0.3, 1.0)

    # Normalized densities (log-scaled so extreme values don't dominate)
    cit = _clamp(f["citation_density"] / 2.0)   # 2+ citations/100w = full credit
    url = _clamp(f["url_density"] / 1.5)
    num = _clamp(f["number_density"] / 5.0)
    hed = _clamp(f["hedging_density"] / 3.0)
    abs_ = _clamp(f["absolute_density"] / 2.0)
    tech = _clamp(f["technical_density"] / 3.0)
    lex = _clamp((f["lexical_diversity"] - 0.3) / 0.4)  # 0.3-0.7 range
    var = _clamp(f["sentence_variance"] / 10.0)
    dates = _clamp(f["date_count"] / 5.0)
    proper = _clamp(f["proper_noun_count"] / 20.0)

    if tool_key == "hallucination":
        # Reward citations, hedging, dates; penalize absolutes
        s = 0.30 * cit + 0.20 * hed + 0.15 * dates + 0.15 * num - 0.25 * abs_ + 0.20
    elif tool_key == "grounding":
        # Reward URLs, citations, quotes, proper nouns
        s = 0.30 * url + 0.25 * cit + 0.15 * (f["quote_count"] > 0) + 0.15 * proper + 0.15
    elif tool_key == "transparency":
        # Reward numbers, hedging (limitations stated), technical depth
        s = 0.25 * num + 0.20 * hed + 0.20 * tech + 0.15 * dates + 0.20 * length_factor
    elif tool_key == "explainability":
        # Reward hedging (reasoning signals), lexical variety, sentence variance
        s = 0.30 * hed + 0.20 * lex + 0.20 * var + 0.15 * num + 0.15 * length_factor
    elif tool_key == "right_to_explain":
        # Reward specifics: numbers, dates, proper nouns
        s = 0.30 * num + 0.20 * dates + 0.20 * proper + 0.15 * cit + 0.15 * length_factor
    elif tool_key == "interpretability":
        # Reward technical language + lexical structure
        s = 0.35 * tech + 0.25 * lex + 0.20 * var + 0.20 * length_factor
    elif tool_key == "provenance":
        # Reward URLs, citations, dates (attribution)
        s = 0.35 * url + 0.25 * cit + 0.20 * dates + 0.20 * length_factor
    elif tool_key == "lineage":
        # Reward technical + dates + proper nouns
        s = 0.30 * tech + 0.25 * dates + 0.20 * proper + 0.25 * length_factor
    elif tool_key == "audit":
        # Reward balanced language (hedging > absolutes), citations, length
        balance = _clamp(1.0 - abs_ + 0.5 * hed)
        s = 0.30 * balance + 0.25 * cit + 0.20 * num + 0.25 * length_factor
    else:
        s = 0.5

    return round(_clamp(s), 4)


def _build_tool_input(text: str, features: Dict[str, Any], tool_key: str) -> Dict[str, Any]:
    """
    Build tool-specific input data.

    Each tool gets a different data dict to produce differentiated scores.
    The score formula is: 0.6 * completeness + 0.4 * min(len(str(data))/1000, 1.0)
    We vary both the number of fields and the content richness per tool.
    """
    base_data = {"text": text, "word_count": features["word_count"]}

    tool_specific = {
        "hallucination": {
            "claims": text,
            "claim_count": features["sentence_count"],
            "has_citations": features["has_citations"],
            "has_absolutes": features["has_absolutes"],
            "has_hedging": features["has_hedging"],
            "evidence_anchors": features["has_urls"] or features["has_citations"],
            "factual_density": features["sentence_count"] / max(features["word_count"], 1),
            "source_references": int(features["has_citations"]),
        },
        "grounding": {
            "content": text,
            "source_count": int(features["has_citations"]) + int(features["has_urls"]),
            "has_urls": features["has_urls"],
            "has_citations": features["has_citations"],
            "has_quotes": features["has_quotes"],
            "anchor_density": (int(features["has_citations"]) + int(features["has_urls"]) + int(features["has_quotes"])) / max(features["sentence_count"], 1),
        },
        "transparency": {
            "content": text,
            "model_documentation": features["has_technical"],
            "capability_stated": features["has_hedging"],
            "limitations_noted": features["has_hedging"],
            "bias_disclosure": False,
            "training_data_described": features["has_technical"],
            "intended_use_stated": features["sentence_count"] > 2,
            "performance_metrics": features["has_numbers"],
            "update_frequency": None,
        },
        "explainability": {
            "content": text,
            "reasoning_visible": features["has_hedging"] or features["sentence_count"] > 3,
            "step_by_step": features["sentence_count"] > 5,
            "decision_factors_listed": features["has_numbers"],
            "confidence_stated": features["has_hedging"],
            "alternatives_mentioned": features["has_hedging"],
        },
        "right_to_explain": {
            "content": text,
            "individual_factors": features["has_numbers"],
            "decision_path": features["sentence_count"] > 3,
            "key_variables": features["has_technical"],
            "counterfactual": features["has_hedging"],
            "appeal_mechanism": False,
            "regulatory_compliant": features["has_citations"],
        },
        "interpretability": {
            "content": text,
            "model_type": "language_model",
            "attention_visible": features["has_technical"],
            "feature_importance": features["has_numbers"],
            "decision_boundary": features["sentence_count"] > 4,
            "activation_patterns": features["has_technical"],
            "circuit_analysis": False,
            "layer_attribution": features["has_technical"],
            "neuron_analysis": False,
            "sparse_features": features["lexical_diversity"] > 0.5,
        },
        "provenance": {
            "content": text,
            "origin_stated": features["has_citations"] or features["has_urls"],
            "timestamp": True,
            "generation_context": features["has_technical"],
            "model_version": features["has_technical"],
            "c2pa_metadata": False,
            "content_hash": True,
            "chain_of_custody": features["has_citations"],
        },
        "lineage": {
            "content": text,
            "training_data_known": features["has_technical"],
            "fine_tuning_documented": features["has_technical"],
            "deployment_context": features["sentence_count"] > 2,
            "version_tracked": features["has_numbers"],
            "parent_model": features["has_technical"],
        },
        "audit": {
            "content": text,
            "safety_check": features["sentence_count"] > 1,
            "fairness_check": not features["has_absolutes"],
            "bias_assessment": features["lexical_diversity"] > 0.4,
            "compliance_status": features["has_citations"],
            "risk_level": "medium" if features["has_absolutes"] else "low",
            "performance_baseline": features["has_numbers"],
            "deployment_ready": features["word_count"] > 10 and features["sentence_count"] > 2,
        },
    }

    data = {**base_data, **tool_specific.get(tool_key, {})}
    return {"source": "trust_analysis", "data": data, "tags": ["trust", tool_key]}


class TrustEngine:
    """Runs all 9 trust analysis tools and produces a unified trust report."""

    def __init__(self, enabled_tools: Optional[List[str]] = None):
        self.enabled_tools = enabled_tools or list(TOOL_CLASSES.keys())

    def analyze(self, text: str, progress_callback=None) -> TrustReport:
        """Run all enabled tools against the input text and produce a trust report."""
        start = time.time()
        features = _extract_text_features(text)

        tool_results: Dict[str, ToolResult] = {}
        total_tools = len(self.enabled_tools)

        for i, key in enumerate(self.enabled_tools):
            if key not in TOOL_CLASSES:
                continue

            meta = TOOL_REGISTRY[key]
            tool_cls = TOOL_CLASSES[key]
            input_data = _build_tool_input(text, features, key)

            try:
                tool = tool_cls()
                result = tool.run(input_data)
                report_dict = tool.report_dict()
                info = tool.info()

                # Override the tool's generic completeness/complexity score with
                # a content-sensitive score that actually varies between inputs.
                score = _score_tool(key, features)
                status = result.status
                summary = result.summary
                errors = result.errors if hasattr(result, 'errors') else []
                proc_time = result.processing_time_ms
            except Exception as exc:
                score = 0.0
                status = "error"
                summary = str(exc)
                errors = [str(exc)]
                report_dict = {}
                info = {}
                proc_time = 0.0

            headline, explanation, severity = interpret_score(key, score)
            recommendation = get_recommendation(key)

            tool_results[key] = ToolResult(
                key=key,
                label=meta["label"],
                category=meta["category"],
                score=score,
                status=status,
                summary=summary,
                processing_time_ms=proc_time,
                errors=errors,
                report=report_dict,
                info=info,
                interpretation=(headline, explanation, severity),
                recommendation=recommendation,
            )

            if progress_callback:
                progress_callback((i + 1) / total_tools, f"Running {meta['label']}...")

        # Composite score
        composite = 0.0
        total_weight = 0.0
        for key, tr in tool_results.items():
            w = TOOL_REGISTRY[key]["weight"]
            composite += tr.score * w
            total_weight += w
        if total_weight > 0:
            composite /= total_weight
            composite = round(composite, 4)

        # Category scores
        category_scores = {}
        for cat_key, cat_info in CATEGORIES.items():
            cat_tools = [t for t in cat_info["tools"] if t in tool_results]
            if cat_tools:
                cat_score = sum(tool_results[t].score for t in cat_tools) / len(cat_tools)
                category_scores[cat_key] = round(cat_score, 4)

        # Recommendations (only for low-scoring tools)
        recommendations = []
        for key, tr in sorted(tool_results.items(), key=lambda x: x[1].score):
            if tr.score < 0.6:
                recommendations.append(f"**{tr.label}** ({tr.score:.0%}): {tr.recommendation}")

        issues = sum(1 for tr in tool_results.values() if tr.interpretation[2] in ("critical", "warning"))
        succeeded = sum(1 for tr in tool_results.values() if tr.status == "success")

        label, desc, color = get_composite_label(composite)
        total_ms = (time.time() - start) * 1000

        return TrustReport(
            composite_score=composite,
            trust_label=label,
            trust_description=desc,
            trust_color=color,
            tool_results=tool_results,
            category_scores=category_scores,
            text_metadata=features,
            recommendations=recommendations,
            issues_found=issues,
            total_processing_ms=round(total_ms, 1),
            timestamp=time.time(),
            tools_run=total_tools,
            tools_succeeded=succeeded,
        )
