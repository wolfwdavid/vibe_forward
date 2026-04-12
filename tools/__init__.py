"""
AI Trust Tools — unified package for all 10 analysis and visualization tools.
"""

from .hallucination_detect import HallucinationDetect
from .grounding_engine import GroundingEngine
from .interpretability_engine import InterpretabilityEngine
from .transparency_report import TransparencyReport
from .explainability_doc import ExplainabilityDoc
from .right_to_explain import RightToExplain
from .provenance_tracker import ProvenanceTracker
from .model_audit import ModelAudit
from .model_lineage import ModelLineage

# Lazy import — dashboard_builder requires numpy which may not be available
# in all environments (e.g. Pyodide). Import it explicitly when needed.
try:
    from .dashboard_builder import AIDashboardBuilder
except ImportError:
    AIDashboardBuilder = None

__all__ = [
    "HallucinationDetect",
    "GroundingEngine",
    "InterpretabilityEngine",
    "TransparencyReport",
    "ExplainabilityDoc",
    "RightToExplain",
    "ProvenanceTracker",
    "ModelAudit",
    "ModelLineage",
    "AIDashboardBuilder",
]
