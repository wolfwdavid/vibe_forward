"""
Content Provenance Tracker — Tool #10203

Tracks AI content provenance with C2PA standards

Modules
-------
core : ProvenanceTracker orchestrator
models : Data structures and domain objects
engine : Core processing logic
analyzer : Analysis and scoring
validator : Validation and constraint checking
config : Configuration management
reporter : Reporting and export

Quick start
-----------
>>> from ai_tools.10203_provenance_tracker import ProvenanceTracker
>>> tool = ProvenanceTracker()
>>> result = tool.run({"source": "sample input"})
>>> print(result.summary)
"""

from .core import ProvenanceTracker
from .models import (
    ProvenanceTrackerConfig,
    ProvenanceTrackerResult,
    ProvenanceTrackerRecord,
    ProvenanceTrackerStats,
)
from .engine import ProvenanceTrackerEngine
from .analyzer import ProvenanceTrackerAnalyzer
from .validator import ProvenanceTrackerValidator
from .config import ProvenanceTrackerSettings
from .reporter import ProvenanceTrackerReporter

VERSION = "1.0.0"
__version__ = VERSION
__all__ = [
    "ProvenanceTracker",
    "ProvenanceTrackerConfig",
    "ProvenanceTrackerResult",
    "ProvenanceTrackerRecord",
    "ProvenanceTrackerStats",
    "ProvenanceTrackerEngine",
    "ProvenanceTrackerAnalyzer",
    "ProvenanceTrackerValidator",
    "ProvenanceTrackerSettings",
    "ProvenanceTrackerReporter",
    "VERSION",
]
