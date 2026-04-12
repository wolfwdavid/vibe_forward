"""
Explainability Document Gen — Tool #10197

Generates explainability documentation

Modules
-------
core : ExplainabilityDoc orchestrator
models : Data structures and domain objects
engine : Core processing logic
analyzer : Analysis and scoring
validator : Validation and constraint checking
config : Configuration management
reporter : Reporting and export

Quick start
-----------
>>> from ai_tools.10197_explainability_doc import ExplainabilityDoc
>>> tool = ExplainabilityDoc()
>>> result = tool.run({"source": "sample input"})
>>> print(result.summary)
"""

from .core import ExplainabilityDoc
from .models import (
    ExplainabilityDocConfig,
    ExplainabilityDocResult,
    ExplainabilityDocRecord,
    ExplainabilityDocStats,
)
from .engine import ExplainabilityDocEngine
from .analyzer import ExplainabilityDocAnalyzer
from .validator import ExplainabilityDocValidator
from .config import ExplainabilityDocSettings
from .reporter import ExplainabilityDocReporter

VERSION = "1.0.0"
__version__ = VERSION
__all__ = [
    "ExplainabilityDoc",
    "ExplainabilityDocConfig",
    "ExplainabilityDocResult",
    "ExplainabilityDocRecord",
    "ExplainabilityDocStats",
    "ExplainabilityDocEngine",
    "ExplainabilityDocAnalyzer",
    "ExplainabilityDocValidator",
    "ExplainabilityDocSettings",
    "ExplainabilityDocReporter",
    "VERSION",
]
