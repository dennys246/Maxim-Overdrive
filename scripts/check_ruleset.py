"""Compare main's required status checks with O102's list (B49).

Which checks a merge into main must pass is a GitHub setting (the ``main-protection`` ruleset), so nothing in the tree
can see it drift. The nightly's ``ruleset`` job saves ``gh api repos/<repo>/rules/branches/main``, the rules that apply
to main from every ruleset, and this script exits ``DRIFT`` (3), naming each difference, when the required checks are
not exactly O102's list. A crash exits 1 and a bad command line 2, so the job opens its "differ from O102" issue only on
a real drift.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

# O102 (owner, 2026-11-30): golden and both Linux gate jobs; macOS runs on every PR but doesn't gate the merge. The
# Linux jobs are named for their pinned image (O153). O169 (owner, 2026-12-13) adds the Windows shader job. O188 (owner,
# 2026-12-17) makes ubuntu 3.12 advisory: it skips coverage, so the 3.14 job is the one that gates. This tuple is the
# list's one statement; B49 cites it.
REQUIRED = ("golden", "prepush (ubuntu-26.04, 3.14)", "windows-shaders")
DRIFT = 3  # not 1, which an uncaught exception also gives


def required_checks(rules: list[dict[str, Any]]) -> set[str]:
    """The checks every ruleset on main requires, together (the endpoint lists one rule per ruleset)."""
    status = [r for r in rules if r["type"] == "required_status_checks"]
    return {c["context"] for r in status for c in r["parameters"]["required_status_checks"]}


def findings(rules: list[dict[str, Any]]) -> list[str]:
    got, want = required_checks(rules), set(REQUIRED)
    extra = [f"required on main but not in O102: {c}" for c in sorted(got - want)]
    missing = [f"in O102 but not required on main: {c}" for c in sorted(want - got)]
    return extra + missing


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("rules", type=Path, help="gh api repos/<repo>/rules/branches/main")
    rules = json.loads(parser.parse_args(argv).rules.read_text())
    problems = findings(rules)
    for problem in problems:
        print(problem)
    print(f"ruleset: {'differs from' if problems else 'matches'} O102 ({len(REQUIRED)} required checks)")
    return DRIFT if problems else 0


if __name__ == "__main__":  # pragma: no cover - the command line; main() is tested directly
    sys.exit(main(sys.argv[1:]))
