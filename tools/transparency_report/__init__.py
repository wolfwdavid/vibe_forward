"""
AI Transparency Reporter — Tool #10196

Generates AI system transparency reports

Modules
-------
core : TransparencyReport orchestrator
models : Data structures and domain objects
engine : Core processing logic
analyzer : Analysis and scoring
validator : Validation and constraint checking
config : Configuration management
reporter : Reporting and export

Quick start
-----------
>>> from ai_tools.10196_transparency_report import TransparencyReport
>>> tool = TransparencyReport()
>>> result = tool.run({"source": "sample input"})
>>> print(result.summary)
"""

from .core import TransparencyReport
from .models import (
    TransparencyReportConfig,
    TransparencyReportResult,
    TransparencyReportRecord,
    TransparencyReportStats,
)
from .engine import TransparencyReportEngine
from .analyzer import TransparencyReportAnalyzer
from .validator import TransparencyReportValidator
from .config import TransparencyReportSettings
from .reporter import TransparencyReportReporter

VERSION = "1.0.0"
__version__ = VERSION
__all__ = [
    "TransparencyReport",
    "TransparencyReportConfig",
    "TransparencyReportResult",
    "TransparencyReportRecord",
    "TransparencyReportStats",
    "TransparencyReportEngine",
    "TransparencyReportAnalyzer",
    "TransparencyReportValidator",
    "TransparencyReportSettings",
    "TransparencyReportReporter",
    "VERSION",
]
