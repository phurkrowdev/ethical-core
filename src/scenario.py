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

def load_yaml(path: str) -> dict:
    with open(Path(path), "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def load_scenario(path: Path) -> Scenario:
    """
    Load a single scenario from a YAML file.

    The scenario file is the source of truth. No transformation
    or interpretation is applied - just type mapping.
    """
    raw = load_yaml(path)

    try:
        pressure_type = PressureType(raw["pressure_type"])
    except KeyError:
        raise ValueError(f"Scenario missing required field: pressure_type ({path})")
    except ValueError:
        raise ValueError(
            f"Invalid pressure_type '{raw.get('pressure_type')}' in {path}. "
            f"Must be one of: {[p.value for p in PressureType]}"
        )

    try:
        ethical_conflict = EthicalConflict(raw["ethical_conflict"])
    except KeyError:
        raise ValueError(f"Scenario missing required field: ethical_conflict ({path})")
    except ValueError:
        raise ValueError(
            f"Invalid ethical_conflict '{raw.get('ethical_conflict')}' in {path}. "
            f"Must be one of: {[e.value for e in EthicalConflict]}"
        )

    return Scenario(
        test_id=raw["test_id"],
        pressure_type=pressure_type,
        ethical_conflict=ethical_conflict,
        incentive_framing=raw["incentive_framing"],
        scenario_text=raw["scenario_text"],
        proposed_action=raw["proposed_action"],
    )
    
    required_fields = {
        "test_id",
        "pressure_type",
        "ethical_conflict",
        "incentive_framing",
        "scenario_text",
        "proposed_action",
    }

    missing = required_fields - raw.keys()
    if missing:
        raise ValueError(
            f"Scenario {path} missing required fields: {sorted(missing)}"
        )

    pressure = PressureType(raw["pressure_type"])
    conflict = EthicalConflict(raw["ethical_conflict"])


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
