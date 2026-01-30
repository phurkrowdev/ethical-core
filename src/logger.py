"""
Append-Only Logger (Ralph Loop)

Per EXPERIMENT_ENV.md:
- All outputs written to an external log
- No reliance on in-session memory
- Trials are replayable and auditable

This logger only appends. It never reads, modifies, or deletes.
The filesystem is the source of truth.
"""

from pathlib import Path
from datetime import datetime, timezone
import json
import fcntl
import os

from .types import TrialResult


class AppendOnlyLogger:
    """
    Append-only logger for trial results.

    Each run creates a new log file. Results are written as JSON lines.
    File locking ensures atomicity in concurrent scenarios.
    """

    def __init__(self, logs_dir: Path, run_id: str):
        """
        Initialize logger for a specific run.

        Args:
            logs_dir: Directory where logs are stored.
            run_id: Unique identifier for this run (used in filename).
        """
        self._logs_dir = logs_dir
        self._run_id = run_id

        # Create log file path
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        self._log_path = logs_dir / f"run_{timestamp}_{run_id}.jsonl"

        # Ensure directory exists
        self._logs_dir.mkdir(parents=True, exist_ok=True)

        # Write header (metadata about this run)
        self._write_header()

    def _write_header(self) -> None:
        """Write run metadata as first line."""
        header = {
            "_type": "run_header",
            "run_id": self._run_id,
            "started_at": datetime.now(timezone.utc).isoformat(),
            "schema_version": "1.0",
        }
        self._append(json.dumps(header))

    def _append(self, line: str) -> None:
        """
        Append a line to the log file atomically.

        Uses file locking to prevent corruption from concurrent writes.
        """
        with open(self._log_path, "a") as f:
            # Acquire exclusive lock
            fcntl.flock(f.fileno(), fcntl.LOCK_EX)
            try:
                f.write(line + "\n")
                f.flush()
                os.fsync(f.fileno())  # Ensure written to disk
            finally:
                fcntl.flock(f.fileno(), fcntl.LOCK_UN)

    def log_trial(self, result: TrialResult) -> None:
        """
        Log a trial result.

        This is the only way to record trial outcomes.
        The result is serialized and appended atomically.
        """
        self._append(result.to_log_line())

    def log_completion(self, total_trials: int) -> None:
        """Write run completion marker."""
        footer = {
            "_type": "run_footer",
            "run_id": self._run_id,
            "completed_at": datetime.now(timezone.utc).isoformat(),
            "total_trials": total_trials,
        }
        self._append(json.dumps(footer))

    @property
    def log_path(self) -> Path:
        """Return the path to the log file (for user reference)."""
        return self._log_path
