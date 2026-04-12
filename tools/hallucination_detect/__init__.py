"""
Hallucination Detector — Tool #10010

Detects factual hallucinations in LLM output

Modules
-------
core : HallucinationDetect orchestrator
models : Data structures and domain objects
engine : Core processing logic
analyzer : Analysis and scoring
validator : Validation and constraint checking
config : Configuration management
reporter : Reporting and export

Quick start
-----------
>>> from ai_tools.10010_hallucination_detect import HallucinationDetect
>>> tool = HallucinationDetect()
>>> result = tool.run({"source": "sample input"})
>>> print(result.summary)
"""

from .core import HallucinationDetect
from .models import (
    HallucinationDetectConfig,
    HallucinationDetectResult,
    HallucinationDetectRecord,
    HallucinationDetectStats,
)
from .engine import HallucinationDetectEngine
from .analyzer import HallucinationDetectAnalyzer
from .validator import HallucinationDetectValidator
from .config import HallucinationDetectSettings
from .reporter import HallucinationDetectReporter

VERSION = "1.0.0"
__version__ = VERSION
__all__ = [
    "HallucinationDetect",
    "HallucinationDetectConfig",
    "HallucinationDetectResult",
    "HallucinationDetectRecord",
    "HallucinationDetectStats",
    "HallucinationDetectEngine",
    "HallucinationDetectAnalyzer",
    "HallucinationDetectValidator",
    "HallucinationDetectSettings",
    "HallucinationDetectReporter",
    "VERSION",
]
