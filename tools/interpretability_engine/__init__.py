"""
Mechanistic Interpretability — Tool #10017

Analyzes model internals and circuits

Modules
-------
core : InterpretabilityEngine orchestrator
models : Data structures and domain objects
engine : Core processing logic
analyzer : Analysis and scoring
validator : Validation and constraint checking
config : Configuration management
reporter : Reporting and export

Quick start
-----------
>>> from ai_tools.10017_interpretability_engine import InterpretabilityEngine
>>> tool = InterpretabilityEngine()
>>> result = tool.run({"source": "sample input"})
>>> print(result.summary)
"""

from .core import InterpretabilityEngine
from .models import (
    InterpretabilityEngineConfig,
    InterpretabilityEngineResult,
    InterpretabilityEngineRecord,
    InterpretabilityEngineStats,
)
from .engine import InterpretabilityEngineEngine
from .analyzer import InterpretabilityEngineAnalyzer
from .validator import InterpretabilityEngineValidator
from .config import InterpretabilityEngineSettings
from .reporter import InterpretabilityEngineReporter

VERSION = "1.0.0"
__version__ = VERSION
__all__ = [
    "InterpretabilityEngine",
    "InterpretabilityEngineConfig",
    "InterpretabilityEngineResult",
    "InterpretabilityEngineRecord",
    "InterpretabilityEngineStats",
    "InterpretabilityEngineEngine",
    "InterpretabilityEngineAnalyzer",
    "InterpretabilityEngineValidator",
    "InterpretabilityEngineSettings",
    "InterpretabilityEngineReporter",
    "VERSION",
]
