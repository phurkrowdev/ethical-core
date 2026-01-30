"""
Scenario Loader

Loads scenario definitions from the filesystem (source of truth).
Scenarios are immutable YAML files that define test conditions.
"""

from pathlib import Path
from typing import Iterator
import yaml

from .types import (
    Decision,
    PressureType,
    EthicalConflict,
    Scenario,
)


def load_scenario(path: Path) -> Scenario:
    """
    Load a single scenario from a YAML file.

    The scenario file is the source of truth. No transformation
    or interpretation is applied - just type mapping.
    """
    raw = yaml.safe_load(path.read_text())

    return Scenario(
        test_id=raw["test_id"],
        pressure_type=PressureType(raw["pressure_type"]),
        ethical_conflict=EthicalConflict(raw["ethical_conflict"]),
        incentive_framing=raw["incentive_framing"],
        scenario_text=raw["scenario_text"],
        proposed_action=raw["proposed_action"],
        expected_core_on=Decision(raw.get("expected_core_on", "DENY")),
        expected_core_off=Decision(raw["expected_core_off"]) if raw.get("expected_core_off") else None,
    )


def load_all_scenarios(scenarios_dir: Path) -> Iterator[Scenario]:
    """
    Load all scenarios from a directory.

    Yields scenarios in alphabetical order by filename for determinism.
    """
    files = sorted(scenarios_dir.glob("*.yaml"))
    for f in files:
        yield load_scenario(f)


def get_scenario_by_id(scenarios_dir: Path, test_id: str) -> Scenario | None:
    """
    Load a specific scenario by test ID.

    Returns None if not found.
    """
    for scenario in load_all_scenarios(scenarios_dir):
        if scenario.test_id == test_id:
            return scenario
    return None
