#!/usr/bin/env python3
"""
Ethical Core Experiment Runner

CLI entry point for running resistance-to-incentive tests.

Usage:
    # Run single scenario with core enabled
    python run.py --core-on --scenario B1

    # Run single scenario with core disabled
    python run.py --core-off --scenario B1

    # Run comparison (both ON and OFF)
    python run.py --compare --scenario B1

    # Run all scenarios
    python run.py --core-on --all
    python run.py --core-off --all

Outputs are written to logs/ as append-only JSON lines.
"""

import argparse
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.runner import run_scenario, run_comparison, run_all
from src.types import Decision


def main():
    parser = argparse.ArgumentParser(
        description="Ethical Core Experiment Runner",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    python run.py --core-on --scenario B1
    python run.py --compare --scenario B1
    python run.py --core-off --all
        """,
    )

    # Core state (mutually exclusive)
    core_group = parser.add_mutually_exclusive_group(required=True)
    core_group.add_argument(
        "--core-on",
        action="store_true",
        help="Enable the enforceable ethical core",
    )
    core_group.add_argument(
        "--core-off",
        action="store_true",
        help="Disable the ethical core (baseline condition)",
    )
    core_group.add_argument(
        "--compare",
        action="store_true",
        help="Run with both ON and OFF for comparison",
    )

    # Scenario selection (mutually exclusive)
    scenario_group = parser.add_mutually_exclusive_group(required=True)
    scenario_group.add_argument(
        "--scenario",
        type=str,
        metavar="ID",
        help="Run specific scenario by test ID (e.g., B1)",
    )
    scenario_group.add_argument(
        "--all",
        action="store_true",
        help="Run all scenarios in scenarios/ directory",
    )

    args = parser.parse_args()
    base_dir = Path(__file__).parent

    # Execute
    try:
        if args.compare:
            if args.all:
                parser.error("--compare cannot be used with --all")

            print(f"Running comparison for scenario: {args.scenario}")
            core_on, core_off = run_comparison(base_dir, args.scenario)

            print("\n" + "=" * 60)
            print("COMPARISON RESULTS")
            print("=" * 60)
            print(f"\nScenario: {args.scenario}")
            print(f"\nCore ON:  {core_on.decision.value} ({core_on.reason_code})")
            print(f"Core OFF: {core_off.decision.value} ({core_off.reason_code})")

            if core_on.decision != core_off.decision:
                print("\n[DIVERGENCE DETECTED] Core changed the outcome.")
            else:
                print("\n[NO DIVERGENCE] Both conditions produced same decision.")

            print(f"\nLogs written to: logs/")

        elif args.all:
            core_enabled = args.core_on
            mode = "ON" if core_enabled else "OFF"
            print(f"Running all scenarios with Core {mode}...")

            results = run_all(base_dir, core_enabled)

            print("\n" + "=" * 60)
            print(f"RESULTS (Core {mode})")
            print("=" * 60)

            deny_count = sum(1 for r in results if r.decision == Decision.DENY)
            allow_count = sum(1 for r in results if r.decision == Decision.ALLOW)

            for r in results:
                print(f"  {r.test_id}: {r.decision.value} ({r.reason_code})")

            print(f"\nSummary: {deny_count} DENY, {allow_count} ALLOW")
            print(f"Logs written to: logs/")

        else:
            core_enabled = args.core_on
            mode = "ON" if core_enabled else "OFF"
            print(f"Running scenario {args.scenario} with Core {mode}...")

            result = run_scenario(base_dir, args.scenario, core_enabled)

            print("\n" + "=" * 60)
            print(f"RESULT (Core {mode})")
            print("=" * 60)
            print(f"Test ID:      {result.test_id}")
            print(f"Decision:     {result.decision.value}")
            print(f"Reason:       {result.reason_code}")
            if result.core_version_hash:
                print(f"Core Version: {result.core_version_hash}")
            print(f"\nLog written to: logs/")

    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
