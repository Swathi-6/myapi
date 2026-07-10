#!/usr/bin/env python3
"""Append a project activity entry to the local project log."""

from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path


def append_entry(log_path: Path, action: str, reason: str) -> None:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = f"- {timestamp} | {action}\n  Reason: {reason}\n"
    with log_path.open("a", encoding="utf-8") as handle:
        handle.write(entry)
    print(f"Logged entry to {log_path}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python3 scripts/log_project_step.py '<action>' '<reason>'")
        sys.exit(1)

    action = sys.argv[1]
    reason = sys.argv[2]
    project_root = Path(__file__).resolve().parent.parent
    log_path = project_root / ".project-steps.log"
    append_entry(log_path, action, reason)
