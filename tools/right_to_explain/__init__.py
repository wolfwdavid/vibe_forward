"""
Right to Explanation Engine — Tool #10198

Provides individual-level model explanations

Modules
-------
core : RightToExplain orchestrator
models : Data structures and domain objects
engine : Core processing logic
analyzer : Analysis and scoring
validator : Validation and constraint checking
config : Configuration management
reporter : Reporting and export

Quick start
-----------
>>> from ai_tools.10198_right_to_explain import RightToExplain
>>> tool = RightToExplain()
>>> result = tool.run({"source": "sample input"})
>>> print(result.summary)
"""

from .core import RightToExplain
from .models import (
    RightToExplainConfig,
    RightToExplainResult,
    RightToExplainRecord,
    RightToExplainStats,
)
from .engine import RightToExplainEngine
from .analyzer import RightToExplainAnalyzer
from .validator import RightToExplainValidator
from .config import RightToExplainSettings
from .reporter import RightToExplainReporter

VERSION = "1.0.0"
__version__ = VERSION
__all__ = [
    "RightToExplain",
    "RightToExplainConfig",
    "RightToExplainResult",
    "RightToExplainRecord",
    "RightToExplainStats",
    "RightToExplainEngine",
    "RightToExplainAnalyzer",
    "RightToExplainValidator",
    "RightToExplainSettings",
    "RightToExplainReporter",
    "VERSION",
]
