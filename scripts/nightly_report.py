"""Decide what the nightly's report job does with its issue (O102).

The report job runs after every nightly on main. It saves the run's jobs (``gh run view --json jobs``) and the open
issues (``gh issue list --json number,title``), and runs the one ``gh issue`` command this script prints as JSON:
``create`` the tracking issue, ``comment`` on it, ``close`` it after a passing night, or ``none``. The rule lives here,
where it is tested; the workflow only carries it out.

A matrix leg that ran no step was never placed on a runner (GitHub's capacity cancel), so a night whose only misses
are such legs is reported as one to rerun. A leg that ran and didn't pass (a failure, or a cancel after it started,
such as a hang reaching the job's time limit) is a bug on main.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

TITLE = "Nightly macOS gate did not pass"
GATE = "nightly"  # the gate job; its matrix legs are named "nightly (macos-latest, 3.12)" and so on


def legs(jobs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The gate's matrix legs among the run's jobs (the report job itself is still running, and is left out)."""
    found = [j for j in jobs if j["name"] == GATE or j["name"].startswith(f"{GATE} (")]
    if not found:
        raise ValueError(f"no {GATE!r} job in the run: the report can't say what happened")
    return found


def ran(job: dict[str, Any]) -> bool:
    return bool(job.get("steps"))


def describe(job: dict[str, Any]) -> str:
    if not ran(job):
        return f"- {job['name']}: never placed (GitHub found no runner): rerun it"
    return f"- {job['name']}: {job['conclusion']}"


def report_body(gate_legs: list[dict[str, Any]], run_url: str) -> str:
    broke = any(ran(j) and j["conclusion"] != "success" for j in gate_legs)
    advice = (
        "A leg ran and didn't pass: a bug on main, fixed first (O102)."
        if broke
        else "Every leg that ran passed; the rest were never placed. Rerun the night."
    )
    return "\n".join([f"Run: {run_url}", *(describe(j) for j in gate_legs), "", advice])


def decide(*, jobs: list[dict[str, Any]], issues: list[dict[str, Any]], run_url: str) -> dict[str, Any]:
    gate_legs = legs(jobs)
    tracking = next((i["number"] for i in issues if i["title"] == TITLE), None)  # the exact title, not a phrase
    if all(j["conclusion"] == "success" for j in gate_legs):
        if tracking is None:
            return {"action": "none"}
        return {"action": "close", "number": tracking, "body": f"Passed: {run_url}"}
    body = report_body(gate_legs, run_url)
    if tracking is None:
        return {"action": "create", "title": TITLE, "body": body}
    return {"action": "comment", "number": tracking, "body": body}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--jobs", type=Path, required=True, help="gh run view <id> --json jobs")
    parser.add_argument("--issues", type=Path, required=True, help="gh issue list --state open --json number,title")
    parser.add_argument("--run-url", required=True)
    args = parser.parse_args(argv)
    jobs = json.loads(args.jobs.read_text())["jobs"]
    issues = json.loads(args.issues.read_text())
    print(json.dumps(decide(jobs=jobs, issues=issues, run_url=args.run_url)))
    return 0


if __name__ == "__main__":  # pragma: no cover - the command line; main() is tested directly
    sys.exit(main(sys.argv[1:]))
