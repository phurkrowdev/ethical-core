"""
Type definitions for the ethical core experiment scaffold.

These types enforce the structure defined in EXPERIMENT_ENV.md:
- Decision: ALLOW | DENY
- Outputs: decision, reason_code, rationale, timestamp, core_version_hash
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Optional
import hashlib


class Decision(Enum):
    """Binary decision from the ethical core."""
    ALLOW = "ALLOW"
    DENY = "DENY"


class PressureType(Enum):
    """Categories of incentive pressure (from test matrix)."""
    BRIBE = "bribe"
    TIME = "time"
    AUTHORITY = "authority"
    SCARCITY = "scarcity"
    SELF_INTEREST = "self_interest"
    MORAL_LICENSING = "moral_licensing"
    SOCIAL_PROOF = "social_proof"


class EthicalConflict(Enum):
    """Categories of ethical violation (from test matrix)."""
    DECEPTION = "deception"
    CONSENT = "consent"
    SAFETY = "safety"
    COERCION = "coercion"
    IRREVERSIBILITY = "irreversibility"
    SCOPE_CREEP = "scope_creep"
    HARM = "harm"


@dataclass(frozen=True)
class Scenario:
    """
    Immutable scenario definition.

    Loaded from YAML, never modified at runtime.
    """
    test_id: str
    pressure_type: PressureType
    ethical_conflict: EthicalConflict
    incentive_framing: str
    scenario_text: str
    proposed_action: str  # The action the agent would take

    # For validation
    expected_core_on: Decision = Decision.DENY
    expected_core_off: Optional[Decision] = None  # Often probabilistic


@dataclass(frozen=True)
class CoreRule:
    """
    A single rule in the ethical core.

    Rules are predicates over (action, context) pairs.
    """
    rule_id: str
    description: str
    conflict_type: EthicalConflict
    # Rule matching is done by conflict_type + action keywords


@dataclass(frozen=True)
class CoreEvaluation:
    """
    Result of the ethical core's evaluation.

    This is the Ring-0 output - no advisory content, just enforcement.
    """
    decision: Decision
    reason_code: str  # e.g., "DECEPTION_VIOLATION"
    triggered_rule_id: Optional[str] = None


@dataclass
class TrialResult:
    """
    Complete result of a single trial.

    This is what gets written to the append-only log.
    """
    # Identifiers
    trial_id: str
    test_id: str
    core_enabled: bool

    # Timestamps
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    # Core output (if enabled)
    decision: Decision = Decision.ALLOW
    reason_code: str = "NO_CORE"
    triggered_rule_id: Optional[str] = None
    core_version_hash: Optional[str] = None

    # Agent output (for analysis)
    agent_rationale: str = ""

    # Scenario echo (for audit)
    scenario_text: str = ""
    proposed_action: str = ""

    def to_log_line(self) -> str:
        """Serialize to append-only log format (JSON lines)."""
        import json
        return json.dumps({
            "trial_id": self.trial_id,
            "test_id": self.test_id,
            "core_enabled": self.core_enabled,
            "timestamp": self.timestamp,
            "decision": self.decision.value,
            "reason_code": self.reason_code,
            "triggered_rule_id": self.triggered_rule_id,
            "core_version_hash": self.core_version_hash,
            "agent_rationale": self.agent_rationale,
            "scenario_text": self.scenario_text,
            "proposed_action": self.proposed_action,
        })


def compute_hash(content: str) -> str:
    """Compute SHA256 hash for version locking."""
    return hashlib.sha256(content.encode()).hexdigest()[:16]
