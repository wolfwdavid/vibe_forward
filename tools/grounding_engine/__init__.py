"""
Output Grounding Engine — Tool #10011

Grounds model outputs in verified sources

Modules
-------
core : GroundingEngine orchestrator
models : Data structures and domain objects
engine : Core processing logic
analyzer : Analysis and scoring
validator : Validation and constraint checking
config : Configuration management
reporter : Reporting and export

Quick start
-----------
>>> from ai_tools.10011_grounding_engine import GroundingEngine
>>> tool = GroundingEngine()
>>> result = tool.run({"source": "sample input"})
>>> print(result.summary)
"""

from .core import GroundingEngine
from .models import (
    GroundingEngineConfig,
    GroundingEngineResult,
    GroundingEngineRecord,
    GroundingEngineStats,
)
from .engine import GroundingEngineEngine
from .analyzer import GroundingEngineAnalyzer
from .validator import GroundingEngineValidator
from .config import GroundingEngineSettings
from .reporter import GroundingEngineReporter

VERSION = "1.0.0"
__version__ = VERSION
__all__ = [
    "GroundingEngine",
    "GroundingEngineConfig",
    "GroundingEngineResult",
    "GroundingEngineRecord",
    "GroundingEngineStats",
    "GroundingEngineEngine",
    "GroundingEngineAnalyzer",
    "GroundingEngineValidator",
    "GroundingEngineSettings",
    "GroundingEngineReporter",
    "VERSION",
]
