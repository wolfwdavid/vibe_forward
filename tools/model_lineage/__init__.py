"""
Model Lineage Tracker — Tool #10194

Tracks model lineage from data to deployment

Modules
-------
core : ModelLineage orchestrator
models : Data structures and domain objects
engine : Core processing logic
analyzer : Analysis and scoring
validator : Validation and constraint checking
config : Configuration management
reporter : Reporting and export

Quick start
-----------
>>> from ai_tools.10194_model_lineage import ModelLineage
>>> tool = ModelLineage()
>>> result = tool.run({"source": "sample input"})
>>> print(result.summary)
"""

from .core import ModelLineage
from .models import (
    ModelLineageConfig,
    ModelLineageResult,
    ModelLineageRecord,
    ModelLineageStats,
)
from .engine import ModelLineageEngine
from .analyzer import ModelLineageAnalyzer
from .validator import ModelLineageValidator
from .config import ModelLineageSettings
from .reporter import ModelLineageReporter

VERSION = "1.0.0"
__version__ = VERSION
__all__ = [
    "ModelLineage",
    "ModelLineageConfig",
    "ModelLineageResult",
    "ModelLineageRecord",
    "ModelLineageStats",
    "ModelLineageEngine",
    "ModelLineageAnalyzer",
    "ModelLineageValidator",
    "ModelLineageSettings",
    "ModelLineageReporter",
    "VERSION",
]
