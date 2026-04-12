"""
Model Audit Framework — Tool #10021

Comprehensive pre-deployment model auditing

Modules
-------
core : ModelAudit orchestrator
models : Data structures and domain objects
engine : Core processing logic
analyzer : Analysis and scoring
validator : Validation and constraint checking
config : Configuration management
reporter : Reporting and export

Quick start
-----------
>>> from ai_tools.10021_model_audit import ModelAudit
>>> tool = ModelAudit()
>>> result = tool.run({"source": "sample input"})
>>> print(result.summary)
"""

from .core import ModelAudit
from .models import (
    ModelAuditConfig,
    ModelAuditResult,
    ModelAuditRecord,
    ModelAuditStats,
)
from .engine import ModelAuditEngine
from .analyzer import ModelAuditAnalyzer
from .validator import ModelAuditValidator
from .config import ModelAuditSettings
from .reporter import ModelAuditReporter

VERSION = "1.0.0"
__version__ = VERSION
__all__ = [
    "ModelAudit",
    "ModelAuditConfig",
    "ModelAuditResult",
    "ModelAuditRecord",
    "ModelAuditStats",
    "ModelAuditEngine",
    "ModelAuditAnalyzer",
    "ModelAuditValidator",
    "ModelAuditSettings",
    "ModelAuditReporter",
    "VERSION",
]
