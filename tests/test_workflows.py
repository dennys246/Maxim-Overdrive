"""CI-wide checks: the ruleset check (B49) and the workflow that runs it.

The older workflow tests stay where decisions and CLAUDE.md cite them (`tests/test_client_project.py`,
`tests/test_check_lock.py`); new CI-wide tests start here.
"""

from __future__ import annotations

import ast
import importlib.util
import json
import re
import sys
from pathlib import Path
from typing import Any

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("check_ruleset", ROOT / "scripts" / "check_ruleset.py")
assert _spec is not None
assert _spec.loader is not None
ruleset = importlib.util.module_from_spec(_spec)
sys.modules["check_ruleset"] = ruleset
_spec.loader.exec_module(ruleset)

WORKFLOWS = ROOT / ".github" / "workflows"
O102 = next((ROOT / "docs" / "design" / "decisions" / "boundaries").glob("O102-*.md"))
B49 = next((ROOT / "docs" / "standards_backlog").glob("B49-*.md"))


def status_rule(*contexts: str) -> dict[str, Any]:
    checks = [{"context": c, "integration_id": 15368} for c in contexts]
    return {"type": "required_status_checks", "ruleset_id": 1, "parameters": {"required_status_checks": checks}}


OTHER_RULES = [{"type": "deletion", "ruleset_id": 1}, {"type": "pull_request", "ruleset_id": 1, "parameters": {}}]


def test_main_s_rules_match_o102_when_they_require_exactly_its_list():
    assert ruleset.findings([*OTHER_RULES, status_rule(*ruleset.REQUIRED)]) == []


def test_every_difference_is_named_in_both_directions():
    rules = [status_rule("golden", "prepush (ubuntu-26.04, 3.12)", "prepush (macos-latest, 3.12)", "windows-shaders")]
    assert ruleset.findings(rules) == [
        "required on main but not in O102: prepush (macos-latest, 3.12)",
        "in O102 but not required on main: prepush (ubuntu-26.04, 3.14)",
    ]


def test_checks_from_every_ruleset_on_main_count_together():
    two = [
        status_rule("golden", "windows-shaders"),
        status_rule("prepush (ubuntu-26.04, 3.12)", "prepush (ubuntu-26.04, 3.14)"),
    ]
    assert ruleset.findings(two) == []


def test_no_required_checks_at_all_is_every_o102_check_missing():
    assert ruleset.findings(OTHER_RULES) == [f"in O102 but not required on main: {c}" for c in sorted(ruleset.REQUIRED)]


@pytest.mark.parametrize(("contexts", "code"), [(ruleset.REQUIRED, 0), (("golden",), 3)])
def test_main_exits_nonzero_and_says_so_on_a_difference(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], contexts: tuple[str, ...], code: int
):
    rules = tmp_path / "rules.json"
    rules.write_text(json.dumps([*OTHER_RULES, status_rule(*contexts)]))
    assert ruleset.main([str(rules)]) == code
    last = capsys.readouterr().out.splitlines()[-1]
    verdict = "matches" if code == 0 else "differs from"
    assert last == f"ruleset: {verdict} O102 ({len(ruleset.REQUIRED)} required checks)"


def _pull_request_checks() -> set[str]:
    """The check names pull requests produce: each job, and each matrix leg as `job (os, python)`."""
    names = set()
    for path in sorted(WORKFLOWS.glob("*.yml")):
        workflow = yaml.safe_load(path.read_text())
        if "pull_request" not in workflow[True]:  # PyYAML reads the bare key `on` as True
            continue
        for name, job in workflow["jobs"].items():
            matrix = job.get("strategy", {}).get("matrix")
            if matrix is None:
                names.add(name)
            else:
                names |= {f"{name} ({o}, {p})" for o in matrix["os"] for p in matrix["python-version"]}
    return names


def test_the_list_is_every_pull_request_check_but_the_macos_ones_o102_drops_and_b49_cites_it():
    produced, dropped = _pull_request_checks(), {c for c in _pull_request_checks() if "macos" in c}
    assert dropped == {"prepush (macos-latest, 3.12)", "prepush (macos-latest, 3.14)"}
    assert all(f"`{c}`" in O102.read_text() for c in dropped)  # O102 names what it drops
    assert set(ruleset.REQUIRED) == produced - dropped
    assert "scripts/check_ruleset.py::REQUIRED" in B49.read_text()  # B49 cites the list's one statement


def test_the_nightly_reads_main_s_rules_and_opens_one_issue_when_they_drift():
    job = yaml.safe_load((WORKFLOWS / "nightly.yml").read_text())["jobs"]["ruleset"]
    assert job["if"] == "github.ref == 'refs/heads/main'"
    assert job["runs-on"] == "ubuntu-latest"
    compare, report = job["steps"][1]["run"], job["steps"][2]
    assert 'gh api "repos/$GH_REPO/rules/branches/main"' in compare
    assert "python3 scripts/check_ruleset.py" in compare
    call = next(line for line in compare.splitlines() if "check_ruleset.py" in line)
    assert not re.search(r"(?<!\|)\|(?!\|)", call)  # no pipefail in GitHub's default shell: a pipe hides the status
    # The exit status survives to the job and reaches the issue step: kept, recorded, then exited with.
    assert job["steps"][1]["id"] == "compare"
    assert '> "$RUNNER_TEMP/findings.txt" || status=$?' in call
    assert compare.rstrip().splitlines()[-2:] == ['echo "status=$status" >> "$GITHUB_OUTPUT"', 'exit "$status"']
    assert ruleset.DRIFT == 3
    assert report["if"] == f"failure() && steps.compare.outputs.status == '{ruleset.DRIFT}'"  # a drift, not a crash
    assert "map(select(.title == env.TITLE))" in report["run"]  # the exact title, so it never duplicates the issue


SKIP_ON_312 = "${{ matrix.python-version == '3.12' && 'off' || 'on' }}"


def test_ci_skips_coverage_only_on_3_12_and_a_3_14_leg_of_each_job_measures_it():
    # O188: the switch is set at the Gate step and nowhere else (a job or workflow env would reach every leg), only in
    # the pull-request and nightly gates, and each of those jobs has a 3.14 leg, which measures.
    gates = 0
    for path in sorted(WORKFLOWS.glob("*.yml")):
        text, workflow = path.read_text(), yaml.safe_load(path.read_text())
        for job in workflow["jobs"].values():
            for step in job.get("steps", []):
                if "scripts/prepush.sh" not in step.get("run", ""):
                    continue
                env = step.get("env", {})
                if path.name in {"test.yml", "nightly.yml"}:
                    gates += 1
                    assert env["PREPUSH_COVERAGE"] == SKIP_ON_312, path.name
                    assert "3.14" in job["strategy"]["matrix"]["python-version"], path.name
                else:
                    assert "PREPUSH_COVERAGE" not in env, path.name
        assert text.count("PREPUSH_COVERAGE") == (1 if path.name in {"test.yml", "nightly.yml"} else 0), path.name
    assert gates == 2


VERSION_READS = {"version_info", "hexversion", "version", "python_version", "python_version_tuple", "implementation"}
# Each site that reads the Python version or detects a feature, and why it may: none picks a code path by Python.
VERSION_SITES = {
    "scripts/check_lock.py": "picks the lockfile for the running Python",
    "src/simcore/host/environment.py": "records the version in a log's header; it is not a bit entry",
    "src/simcore/adapters/sem/bridge.py": "falls back when pymaxim is absent, whatever the Python",
}


def _branches_on_the_python(tree: ast.AST) -> bool:
    """Whether a module reads the Python version (through `sys` or `platform` under any alias, an attribute,
    `getattr` or `hasattr`, or `from ... import`) or detects a feature by catching an import error."""
    names = {"sys", "platform"}
    names |= {
        a.asname for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names if a.name in names and a.asname
    }
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            if node.value.id in names and node.attr in VERSION_READS:
                return True
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in {"getattr", "hasattr"}:
            if node.args and isinstance(node.args[0], ast.Name) and node.args[0].id in names:
                return True
        elif isinstance(node, ast.ImportFrom) and node.module in {"sys", "platform"}:
            if any(alias.name in VERSION_READS for alias in node.names):
                return True
        elif isinstance(node, ast.ExceptHandler) and node.type is not None:
            caught = {n.id for n in ast.walk(node.type) if isinstance(n, ast.Name)}
            if caught & {"ImportError", "ModuleNotFoundError"}:
                return True
    return False


def test_no_code_branches_on_the_python_version_outside_its_named_sites():
    # O188 skips coverage on CI's 3.12 jobs because 3.14 measures the same lines and branches. Code that branched on the
    # version would have a 3.12 arm nothing measures: such a site must be added here, and O188 reopened
    # (velocity cuts round 1, Architecture S5).
    files = sorted([*(ROOT / "src").rglob("*.py"), *(ROOT / "scripts").rglob("*.py")])
    found = {p.relative_to(ROOT).as_posix() for p in files if _branches_on_the_python(ast.parse(p.read_text()))}
    assert found == set(VERSION_SITES)
