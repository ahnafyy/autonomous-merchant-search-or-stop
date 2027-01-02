"""Verify the release-safe aggregate quote check without private rows."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


def verify(expected_path: Path, runner: Path) -> dict:
    expected = json.loads(expected_path.read_text(encoding="utf-8"))
    stored = expected["ucp_reference_checked"]
    result = subprocess.run(
        [sys.executable, "-I", runner.name],
        cwd=runner.parent,
        check=True,
        text=True,
        capture_output=True,
    )
    actual = json.loads(result.stdout)
    comparable = {key: stored[key] for key in actual}
    if actual != comparable:
        raise ValueError("aggregate quote check differs from committed comparison")
    if actual["products"] != 30 or actual["calls"] != 180:
        raise ValueError("unexpected reference panel size")
    return actual


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--expected", type=Path, default=Path("research/quote-comparison.json"))
    parser.add_argument("--runner", type=Path, default=Path("scripts/quote_check.py"))
    args = parser.parse_args()
    print(json.dumps(verify(args.expected, args.runner), sort_keys=True))
