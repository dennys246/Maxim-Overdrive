"""Mechanical checks for the engineering standards in AGENTS.md, one module per check.

1. ``TEMPORARY(...)`` markers and ``pragma: no cover`` reasons: ``lint_markers.py``.
2. Guard citations: every standards rule names the check or backlog row that holds it: ``lint_guards.py``.
3. The coverage floor only ratchets: ``lint_coverage.py``.
4. Size tripwires and the size ratchet: ``lint_sizes.py``.
5. Untrusted input by source: input primitives only in input gates, unsafe decoders nowhere: ``lint_inputs.py``.
6. The gate registry: every entry point untrusted input can reach has a row: ``lint_gates.py``.
7. One owner per contract: no registered vocabulary or signature restated outside its owner, no fold or decision
   table inside a design: ``lint_contracts.py``.
8. Record ids no two branches may share (decisions, lessons) and lesson citations that resolve: ``lint_ids.py``.
9. No home directory in the tree, in any spelling: ``lint_paths.py``.
10. The shared records: their format, the changes they allow, their generated files and relations: ``lint_records.py``.
11. One instructions file, under its ceiling and ending with its marker, and the sealed set kept out of searches:
    ``lint_agent_docs.py``.
12. The tick digest's numbers: every number the base has published keeps its value: ``lint_digest_numbers.py``.
What they read from git comes from ``lint_repo.py``. This module runs them and says what the ratchets could not
compare.

Run: ``python scripts/lint_standards.py [--base REF]`` (exit 1 on any finding). scripts/prepush.sh runs it.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from lint_agent_docs import INSTRUCTIONS, check_agent_docs, check_sealed_ignore
from lint_contracts import check_contracts
from lint_coverage import check_coverage_ratchet, fail_under
from lint_digest_numbers import NUMBERS, check_number_ratchet, digest_numbers
from lint_gates import check_gates
from lint_guards import check_guards
from lint_ids import check_ids
from lint_inputs import check_inputs
from lint_markers import check_markers
from lint_need_names import check_need_names
from lint_paths import check_paths
from lint_records import BASE_PATHS, Base, check_records
from lint_repo import base_pyproject, repository_names, tracked_text_files
from lint_sizes import check_size_ratchet, check_sizes, size_limits
from records_git import Git

ROOT = Path(__file__).resolve().parents[1]


def record_problems(files: dict[str, str], root: Path, base: str | None) -> list[str]:
    """``check_records`` against the merge base with ``base`` (records_layout §5); with no base, nothing to compare.
    The gate's own environment, on purpose: it reads the repository the gate is run in."""
    if base is None:
        return check_records(files, base=None, merging=False)
    git = Git(root, os.environ)
    if not git.ok("rev-parse", "--verify", "-q", f"{base}^{{commit}}"):
        return []  # base_pyproject already reports an unknown --base as a finding
    at = Base(git.files_at(git.merge_base(base), BASE_PATHS))
    return check_records(files, base=at, merging=git.merging())


def published_at(git: Git, base: str) -> list[str]:
    """Where this tree's digest numbers were published: the merge base of ``base`` with HEAD, and during an
    uncommitted merge with what is being merged too (when a resolver reorders), each once. A merge base, not ``base``'s
    tip, so a branch behind main isn't held to numbers it hasn't merged. Only ``base`` publishes: a value on an
    unmerged stack parent may still move (review Dt2; held by adding ``MERGE_HEAD`` itself here)."""
    heads = ["HEAD", "MERGE_HEAD"] if git.merging() else ["HEAD"]
    return list(dict.fromkeys(git.merge_base(base, head) for head in heads))


def number_problems(files: dict[str, str], root: Path, base: str | None) -> tuple[list[str], list[str]]:
    """The digest numbers' ratchet (review As1) against each place they were published, and a note for each that has
    no table to compare. The gate's own environment, on purpose, as ``record_problems``."""
    git = Git(root, os.environ)
    if base is None or not git.ok("rev-parse", "--verify", "-q", f"{base}^{{commit}}"):
        return [], []  # base_pyproject already reports an unknown --base as a finding
    revs = published_at(git, base)
    texts = git.texts_at([f"{rev}:{NUMBERS}" for rev in revs])
    problems = [p for text in texts for p in check_number_ratchet(files.get(NUMBERS), text)]
    notes = [
        f"note: {rev[:12]} has no {NUMBERS} it can read, so the digest-number ratchet has nothing to compare there yet"
        for rev, text in zip(revs, texts, strict=True)
        if text is None or digest_numbers(text) is None
    ]
    return list(dict.fromkeys(problems)), notes


def size_problems(files: dict[str, str], pyproject: str, base_text: str | None) -> list[str]:
    """The size tripwires and their ratchet, both read from ``pyproject.toml``'s limits; with none, the limits' own
    finding alone."""
    limits, problems = size_limits(pyproject)
    if limits is None:
        return problems
    return problems + check_sizes(files, limits) + check_size_ratchet(limits, base_text)


def ratchet_notes(base: str | None, base_text: str | None) -> list[str]:
    """What the ratchets could not compare, said aloud: a base with no pyproject.toml, no coverage floor or no size
    limits leaves that ratchet with nothing to hold, which must show rather than pass silently."""
    if base is None:
        return []
    if base_text is None:
        return [f"note: {base} has no pyproject.toml, so the coverage and size ratchets have nothing to compare yet"]
    notes = []
    if fail_under(base_text) is None:
        notes.append(f"note: {base} has no coverage floor, so the coverage ratchet has nothing to compare yet")
    if size_limits(base_text)[0] is None:
        notes.append(f"note: {base} has no valid size limits, so the size ratchet has nothing to compare yet")
    return notes


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--base",
        help="git ref whose coverage floor and size limits this branch may not loosen, nor its digest numbers move",
    )
    args = parser.parse_args(argv)

    files = tracked_text_files(root)
    problems = check_markers(files, (root / "docs/roadmap.md").read_text())
    guard_problems, held = check_guards(files.get(INSTRUCTIONS, ""), files, root)
    problems += guard_problems
    problems += check_inputs(files)
    problems += check_paths(files)
    problems += check_agent_docs(files, repository_names(root, ignored=True)) + check_sealed_ignore(files)
    designs = any(rel.startswith("docs/design/") for rel in files)
    problems += check_contracts(files) if designs else []
    problems += check_ids(files)
    problems += check_need_names(files)
    problems += record_problems(files, root, args.base)
    engine = any(rel.startswith("src/simcore/") for rel in files)
    problems += check_gates(files) if engine else []
    base_text, base_problems = base_pyproject(root, args.base)
    problems += base_problems
    pyproject = (root / "pyproject.toml").read_text()
    problems += check_coverage_ratchet(pyproject, base_text)
    numbered, number_notes = number_problems(files, root, args.base)
    problems += numbered + size_problems(files, pyproject, base_text)
    for p in problems:
        print(p, file=sys.stderr)
    for n in ([] if base_problems else ratchet_notes(args.base, base_text)) + number_notes:  # a bad ref: a finding
        print(f"lint_standards: {n}")
    if not engine:
        print("lint_standards: note: no engine under src/simcore/, so the gate registry has nothing to hold")
    if not designs:
        print("lint_standards: note: no docs/design/, so the contracts check has nothing to hold")
    verdict = "FAIL" if problems else "PASS"
    print(
        f"lint_standards: {verdict} ({len(problems)} finding(s)); rules enforced by a check: {held.checked} "
        f"({held.partly} of them partly, citing a backlog row too), held only by review (backlog): {held.review_only}"
    )
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
