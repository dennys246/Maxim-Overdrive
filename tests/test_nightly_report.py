"""scripts/nightly_report.py: what the nightly's report job does with its issue (O102)."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("nightly_report", ROOT / "scripts" / "nightly_report.py")
assert _spec is not None
assert _spec.loader is not None
report = importlib.util.module_from_spec(_spec)
sys.modules["nightly_report"] = report
_spec.loader.exec_module(report)

RUN = "https://github.com/o/r/actions/runs/1"
STEP = [{"name": "Set up job"}]


def leg(python: str, conclusion: str, *, ran: bool = True) -> dict[str, Any]:
    return {"name": f"nightly (macos-latest, {python})", "conclusion": conclusion, "steps": STEP if ran else []}


REPORT_JOB = {"name": "report", "conclusion": "", "steps": STEP}  # still running when it reads the run
TRACKING = {"number": 7, "title": report.TITLE}


def test_a_passing_night_closes_the_open_issue_and_does_nothing_without_one():
    jobs = [leg("3.12", "success"), leg("3.14", "success"), REPORT_JOB]
    assert report.decide(jobs=jobs, issues=[TRACKING], run_url=RUN) == {
        "action": "close",
        "number": 7,
        "body": f"Passed: {RUN}",
    }
    assert report.decide(jobs=jobs, issues=[], run_url=RUN) == {"action": "none"}


def test_a_failed_leg_is_a_bug_on_main_and_opens_the_issue():
    decision = report.decide(jobs=[leg("3.12", "failure"), leg("3.14", "success")], issues=[], run_url=RUN)
    assert decision["action"] == "create"
    assert decision["title"] == report.TITLE
    assert decision["body"].splitlines() == [
        f"Run: {RUN}",
        "- nightly (macos-latest, 3.12): failure",
        "- nightly (macos-latest, 3.14): success",
        "",
        "A leg ran and didn't pass: a bug on main, fixed first (O102).",
    ]


def test_a_leg_never_placed_is_a_rerun_not_a_bug_even_when_github_calls_it_a_failure():
    jobs = [leg("3.12", "cancelled", ran=False), leg("3.14", "failure", ran=False), leg("3.12", "success")]
    body = report.decide(jobs=jobs, issues=[TRACKING], run_url=RUN)["body"]
    assert "- nightly (macos-latest, 3.12): never placed (GitHub found no runner): rerun it" in body
    assert "- nightly (macos-latest, 3.14): never placed (GitHub found no runner): rerun it" in body
    assert body.endswith("Every leg that ran passed; the rest were never placed. Rerun the night.")


def test_a_leg_cancelled_after_it_started_is_a_bug_not_a_rerun():
    # A hang reaching the job's time limit, or a runner lost mid-gate: it ran, so GitHub placed it.
    body = report.decide(jobs=[leg("3.12", "cancelled"), leg("3.14", "success")], issues=[], run_url=RUN)["body"]
    assert "- nightly (macos-latest, 3.12): cancelled" in body
    assert body.endswith("A leg ran and didn't pass: a bug on main, fixed first (O102).")


def test_a_bad_night_comments_on_the_issue_with_the_exact_title_only():
    longer = {"number": 3, "title": f"{report.TITLE} on 3.14: flaky?"}  # a phrase search would match it
    jobs = [leg("3.12", "cancelled", ran=False), leg("3.14", "success")]
    assert report.decide(jobs=jobs, issues=[longer, TRACKING], run_url=RUN)["number"] == 7
    assert report.decide(jobs=jobs, issues=[longer], run_url=RUN)["action"] == "create"
    assert report.decide(jobs=jobs, issues=[TRACKING], run_url=RUN)["action"] == "comment"


def test_a_run_without_the_gate_job_is_refused():
    with pytest.raises(ValueError, match="no 'nightly' job"):
        report.decide(
            jobs=[REPORT_JOB, {"name": "nightlyish", "conclusion": "failure", "steps": STEP}], issues=[], run_url=RUN
        )


def test_main_reads_what_the_workflow_saves_and_prints_the_decision(tmp_path: Path, capsys: pytest.CaptureFixture[str]):
    jobs, issues = tmp_path / "jobs.json", tmp_path / "issues.json"
    jobs.write_text(json.dumps({"jobs": [leg("3.12", "failure"), REPORT_JOB]}))
    issues.write_text(json.dumps([TRACKING]))
    assert report.main(["--jobs", str(jobs), "--issues", str(issues), "--run-url", RUN]) == 0
    assert json.loads(capsys.readouterr().out)["action"] == "comment"
