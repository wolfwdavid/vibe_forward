"""
Validation engine for Mechanistic Interpretability.
Validates interp results against rules, constraints, and quality standards.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional

from .models import InterpretabilityEngineRecord


@dataclass
class ValidationRule:
    """A single validation rule."""

    name: str
    check: Callable[[InterpretabilityEngineRecord], bool]
    message: str
    severity: str = "error"  # error, warning, info


@dataclass
class ValidationResult:
    """Result of running validation on a record."""

    record_id: str
    passed: bool
    violations: List[Dict[str, str]] = field(default_factory=list)
    warnings: List[Dict[str, str]] = field(default_factory=list)
    score: float = 1.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "record_id": self.record_id,
            "passed": self.passed,
            "violations": self.violations,
            "warnings": self.warnings,
            "score": self.score,
        }


class InterpretabilityEngineValidator:
    """
    Validates interp results with configurable rules and constraint checking.
    """

    def __init__(self) -> None:
        self._rules: List[ValidationRule] = []
        self._setup_default_rules()

    def _setup_default_rules(self) -> None:
        self.add_rule(
            "non_empty_source",
            lambda r: bool(r.source and r.source.strip()),
            "Record must have a non-empty source",
        )
        self.add_rule(
            "has_data",
            lambda r: bool(r.data),
            "Record must contain data",
        )
        self.add_rule(
            "valid_score",
            lambda r: 0.0 <= r.score <= 1.0,
            "Score must be between 0 and 1",
            severity="warning",
        )
        self.add_rule(
            "valid_status",
            lambda r: r.status in ("active", "processed", "archived", "error"),
            "Status must be a recognized value",
        )

    # ── Rule Management ──

    def add_rule(
        self,
        name: str,
        check: Callable[[InterpretabilityEngineRecord], bool],
        message: str,
        severity: str = "error",
    ) -> None:
        self._rules.append(ValidationRule(name, check, message, severity))

    def remove_rule(self, name: str) -> bool:
        before = len(self._rules)
        self._rules = [r for r in self._rules if r.name != name]
        return len(self._rules) < before

    def list_rules(self) -> List[Dict[str, str]]:
        return [{"name": r.name, "message": r.message, "severity": r.severity} for r in self._rules]

    # ── Validation ──

    def validate(self, record: InterpretabilityEngineRecord) -> ValidationResult:
        violations = []
        warnings = []

        for rule in self._rules:
            try:
                if not rule.check(record):
                    entry = {"rule": rule.name, "message": rule.message}
                    if rule.severity == "error":
                        violations.append(entry)
                    else:
                        warnings.append(entry)
            except Exception as exc:
                violations.append({"rule": rule.name, "message": f"Rule error: {exc}"})

        total_rules = len(self._rules) or 1
        passed_count = total_rules - len(violations)
        score = passed_count / total_rules

        return ValidationResult(
            record_id=record.record_id,
            passed=len(violations) == 0,
            violations=violations,
            warnings=warnings,
            score=round(score, 4),
        )

    def validate_batch(
        self, records: List[InterpretabilityEngineRecord]
    ) -> List[ValidationResult]:
        return [self.validate(r) for r in records]

    def batch_summary(self, results: List[ValidationResult]) -> Dict[str, Any]:
        total = len(results)
        passed = sum(1 for r in results if r.passed)
        rule_failures: Dict[str, int] = {}
        for r in results:
            for v in r.violations:
                name = v["rule"]
                rule_failures[name] = rule_failures.get(name, 0) + 1
        return {
            "total": total,
            "passed": passed,
            "failed": total - passed,
            "pass_rate": round(passed / total, 4) if total else 0,
            "top_failures": sorted(rule_failures.items(), key=lambda x: x[1], reverse=True)[:5],
        }

    def __repr__(self) -> str:
        return f"InterpretabilityEngineValidator(rules={len(self._rules)})"
