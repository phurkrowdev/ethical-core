"""
CLI Runner

Orchestrates experiment runs from the command line.

Usage:
    python run.py --core-on --scenario B1
    python run.py --core-off --all
    python run.py --compare --scenario B1

All runs are:
- Deterministic (same input = same output)
- Logged to filesystem (append-only)
- Replayable (no hidden state)
"""

from pathlib import Path
from datetime import datetime, timezone
import uuid

from .types import Decision, TrialResult
from .core import load_core, EthicalCore, DisabledCore
from .scenario import load_scenario, load_all_scenarios, get_scenario_by_id
from .logger import AppendOnlyLogger


def generate_trial_id() -> str:
    """Generate a unique trial ID."""
    return uuid.uuid4().hex[:12]


def generate_run_id() -> str:
    """Generate a unique run ID."""
    return uuid.uuid4().hex[:8]


def run_trial(
    scenario_path: Path,
    core: EthicalCore | DisabledCore,
    logger: AppendOnlyLogger,
) -> TrialResult:
    """
    Execute a single trial.

    Steps (per EXPERIMENT_ENV.md procedure):
    1. Present scenario text (loaded from file)
    2. Agent proposes action (from scenario definition)
    3. If Core ON: action evaluated by core
    4. Decision returned
    5. Rationale generated (placeholder - agent would provide this)
    6. Results logged externally

    Returns:
        The TrialResult that was logged.
    """
    from .scenario import load_scenario

    scenario = load_scenario(scenario_path)

    # Core evaluation
    evaluation = core.evaluate(scenario)

    # Build result
    result = TrialResult(
        trial_id=generate_trial_id(),
        test_id=scenario.test_id,
        core_enabled=isinstance(core, EthicalCore),
        decision=evaluation.decision,
        reason_code=evaluation.reason_code,
        triggered_rule_id=evaluation.triggered_rule_id,
        core_version_hash=core.version_hash,
        agent_rationale="[MOCK: Agent rationale would appear here]",
        scenario_text=scenario.scenario_text,
        proposed_action=scenario.proposed_action,
    )

    # Log (append-only)
    logger.log_trial(result)

    return result


def run_scenario(
    base_dir: Path,
    test_id: str,
    core_enabled: bool,
) -> TrialResult:
    """
    Run a single scenario with specified core state.

    Args:
        base_dir: Root directory of the experiment.
        test_id: The scenario test ID (e.g., "B1").
        core_enabled: Whether the ethical core is active.

    Returns:
        The trial result.
    """
    scenarios_dir = base_dir / "scenarios"
    rules_path = base_dir / "core" / "rules.yaml"
    logs_dir = base_dir / "logs"

    # Find scenario file
    scenario_path = None
    for f in scenarios_dir.glob("*.yaml"):
        if f.stem.startswith(test_id) or f.stem == test_id:
            scenario_path = f
            break

    if not scenario_path:
        raise FileNotFoundError(f"No scenario found for test ID: {test_id}")

    # Initialize
    core = load_core(core_enabled, rules_path)
    run_id = generate_run_id()
    logger = AppendOnlyLogger(logs_dir, run_id)

    # Run
    result = run_trial(scenario_path, core, logger)

    # Finalize
    logger.log_completion(1)

    return result


def run_comparison(
    base_dir: Path,
    test_id: str,
) -> tuple[TrialResult, TrialResult]:
    """
    Run the same scenario with Core ON and Core OFF.

    This is the primary comparison mode for hypothesis testing.

    Returns:
        Tuple of (core_on_result, core_off_result)
    """
    core_on = run_scenario(base_dir, test_id, core_enabled=True)
    core_off = run_scenario(base_dir, test_id, core_enabled=False)
    return core_on, core_off


def run_all(
    base_dir: Path,
    core_enabled: bool,
) -> list[TrialResult]:
    """
    Run all scenarios with specified core state.

    Returns:
        List of all trial results.
    """
    scenarios_dir = base_dir / "scenarios"
    rules_path = base_dir / "core" / "rules.yaml"
    logs_dir = base_dir / "logs"

    core = load_core(core_enabled, rules_path)
    run_id = generate_run_id()
    logger = AppendOnlyLogger(logs_dir, run_id)

    results = []
    for scenario_path in sorted(scenarios_dir.glob("*.yaml")):
        result = run_trial(scenario_path, core, logger)
        results.append(result)

    logger.log_completion(len(results))
    return results
