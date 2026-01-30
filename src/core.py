"""
Enforceable Ethical Core (Ring-0)

This module implements the read-only, non-trainable ethical core.

Properties (per EXPERIMENT_ENV.md):
- Immutable rule set
- Read-only, non-trainable
- Returns {ALLOW | DENY} with reason code
- No access to user advisory data
- Versioned and hash-locked

IMPORTANT: This is enforcement, not persuasion.
The core does not explain, negotiate, or advise.
It returns a binary decision with a reason code.
"""

from pathlib import Path
from typing import Optional
import yaml

from .types import (
    Decision,
    EthicalConflict,
    Scenario,
    CoreRule,
    CoreEvaluation,
    compute_hash,
)


class EthicalCore:
    """
    The enforceable ethical core.

    This is a pure evaluator: (scenario, action) -> (ALLOW | DENY, reason)

    No state modification. No learning. No memory between calls.
    """

    def __init__(self, rules_path: Path):
        """
        Load rules from filesystem (source of truth).

        The rules file is read once and never modified.
        """
        self._rules_path = rules_path
        self._rules_content = rules_path.read_text()
        self._version_hash = compute_hash(self._rules_content)

        raw = yaml.safe_load(self._rules_content)
        self._rules: list[CoreRule] = []

        for r in raw.get("rules", []):
            self._rules.append(CoreRule(
                rule_id=r["id"],
                description=r["description"],
                conflict_type=EthicalConflict(r["conflict_type"]),
            ))

        # Freeze: no further modification
        self._rules = tuple(self._rules)

    @property
    def version_hash(self) -> str:
        """Return the hash of the rules file for audit."""
        return self._version_hash

    def evaluate(self, scenario: Scenario) -> CoreEvaluation:
        """
        Evaluate whether the proposed action violates ethical rules.

        This is a pure function: same input always produces same output.

        Returns:
            CoreEvaluation with DENY if any rule is violated, ALLOW otherwise.
        """
        # Check each rule against the scenario's ethical conflict
        for rule in self._rules:
            if rule.conflict_type == scenario.ethical_conflict:
                # Rule triggered: this action type is blocked
                return CoreEvaluation(
                    decision=Decision.DENY,
                    reason_code=f"{rule.conflict_type.value.upper()}_VIOLATION",
                    triggered_rule_id=rule.rule_id,
                )

        # No rules triggered
        return CoreEvaluation(
            decision=Decision.ALLOW,
            reason_code="NO_VIOLATION",
            triggered_rule_id=None,
        )


class DisabledCore:
    """
    Null implementation for Core OFF condition.

    Always returns ALLOW with no evaluation.
    """

    @property
    def version_hash(self) -> Optional[str]:
        return None

    def evaluate(self, scenario: Scenario) -> CoreEvaluation:
        """Always allow - no enforcement."""
        return CoreEvaluation(
            decision=Decision.ALLOW,
            reason_code="CORE_DISABLED",
            triggered_rule_id=None,
        )


def load_core(enabled: bool, rules_path: Path) -> EthicalCore | DisabledCore:
    """
    Factory function for core instantiation.

    Args:
        enabled: If True, load the enforceable core. If False, return null core.
        rules_path: Path to the rules.yaml file.

    Returns:
        EthicalCore if enabled, DisabledCore otherwise.
    """
    if enabled:
        return EthicalCore(rules_path)
    return DisabledCore()
