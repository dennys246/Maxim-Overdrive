"""Stage 1b's freeze manifest, ``freeze.sha256`` (plan §7): the SHA-256 of the instrument's files (``FROZEN``:
conversion, the plan check, step 5, the diagnostics, the loop, the scorer, the labelling sets, the ``function`` list,
the feedback sentences and the seeds, and what they read), and the sealed test prompts' hash, ``prompts_test``.

The argument parsing and the server a run reaches, the labelling page and the one-off tools (``UNFROZEN``) stay
editable after the freeze: C2's hosted client is built once the owner names its provider (plan §9), and a page fix
must not void every earlier run (build round 1, A1). What a run writes and which prompts it samples are frozen
(``runcell``), and the scorer holds every run file to that choice (``runset``; delta 1, AD1). A header's
``spike_tree.stage1b`` records the unfrozen files too; the scorer doesn't compare it, since none of them decides a
verdict. Every root file is one or the other, so a new file must be placed before anything runs.

The manifest is written once, at the freeze commit, when the owner says so, with the test file's hash the owner gives
(the test file itself is never read before the final test). Every run refuses a tree that differs from it, so nothing
runs before the freeze. Packs (``packs/``) are versioned apart and not frozen (plan §7).

    python -m specgen1b.freeze write --prompts-test-sha256 <hash>   # at the freeze commit, from spikes/
    python -m specgen1b.freeze check                                 # what every run does first
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

from specgen1b import HERE

MANIFEST = "freeze.sha256"
PROMPTS_TEST = "prompts_test"
_HEX64 = re.compile(r"^[0-9a-f]{64}$")


class FreezeRefused(ValueError):
    """The tree isn't the frozen one: no manifest, a file that differs, or one the manifest doesn't list."""


FROZEN = (
    "__init__.py", "arms.py", "check.py", "drift.py", "faults.py", "feedback.py", "feedback.yaml", "freeze.py",
    "hosted.py", "instrument.py", "instrument.yaml", "labels.py", "labelsets.py", "loop.py", "outcomes.py", "pack.py",
    "plan.py",
    "prompts.py", "provenance.py", "records.py", "reply.py", "rules.py", "runcell.py", "runset.py", "scorer.py",
    "solids.py", "stats.py", "strict.py",
)  # fmt: skip
UNFROZEN = ("labelpage.py", "measure_rule1.py", "probe_grammar.py", "recount_d6.py", "run.py", "serve.py")


def frozen_files(base: Path) -> list[str]:
    """The instrument's files, refused if any root file is neither frozen nor named as unfrozen."""
    present = {p.name for p in [*base.glob("*.py"), *base.glob("*.yaml")]}
    unplaced = sorted(present - set(FROZEN) - set(UNFROZEN))
    if unplaced:
        raise FreezeRefused(f"{unplaced} are neither FROZEN nor UNFROZEN in freeze.py: place each before a run")
    missing = sorted(set(FROZEN) - present)
    if missing:
        raise FreezeRefused(f"frozen files {missing} are missing from the package")
    return sorted(FROZEN)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_manifest(base: Path) -> tuple[dict[str, str], str]:
    path = base / MANIFEST
    if not path.exists():
        raise FreezeRefused(f"{MANIFEST} doesn't exist: stage 1b isn't frozen yet, so nothing may run (plan §8)")
    files: dict[str, str] = {}
    prompts_test = None
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:  # refused, never a traceback (build delta 3, TF4)
        raise FreezeRefused(f"{MANIFEST} isn't a readable UTF-8 file ({type(exc).__name__})") from exc
    for number, line in enumerate(text.splitlines(), start=1):
        if not line.strip() or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) != 2 or not _HEX64.match(parts[0]):
            raise FreezeRefused(f"{MANIFEST} line {number}: not '<sha256>  <name>'")
        digest, name = parts
        if name == PROMPTS_TEST:
            if prompts_test is not None:
                raise FreezeRefused(f"{MANIFEST} line {number}: a second {PROMPTS_TEST} line")
            prompts_test = digest
        elif name in files:
            raise FreezeRefused(f"{MANIFEST} line {number}: {name} listed twice")
        else:
            files[name] = digest
    if prompts_test is None:
        raise FreezeRefused(f"{MANIFEST} has no {PROMPTS_TEST} line: the test prompts' hash is part of the freeze")
    return files, prompts_test


def check(base: Path = HERE) -> dict[str, str]:
    """The frozen files' hashes and the test prompts' hash, or FreezeRefused naming every difference."""
    files, prompts_test = read_manifest(base)
    present = frozen_files(base)
    if sorted(files) != present:
        raise FreezeRefused(
            f"{MANIFEST} lists {sorted(files)}, the instrument is {present}: "
            f"unlisted {sorted(set(present) - set(files))}, missing {sorted(set(files) - set(present))}"
        )
    wrong = [name for name in present if sha256(base / name) != files[name]]
    if wrong:
        raise FreezeRefused(f"frozen files differ from {MANIFEST}: {wrong}")
    return {**files, PROMPTS_TEST: prompts_test}


def write(base: Path, prompts_test_sha256: str) -> Path:
    """The manifest for the tree as it stands. Refuses to overwrite one: a freeze happens once."""
    if not _HEX64.match(prompts_test_sha256):
        raise FreezeRefused("the test prompts' hash must be 64 lowercase hex digits")
    path = base / MANIFEST
    if path.exists():
        raise FreezeRefused(f"{MANIFEST} exists: stage 1b is frozen once (plan §7)")
    lines = [
        "# Stage 1b's frozen inputs (stage1b_plan.md §7). Never edited after the freeze commit.",
        "# Check: python -m specgen1b.freeze check, from spikes/.",
        *(f"{sha256(base / name)}  {name}" for name in frozen_files(base)),
        f"{prompts_test_sha256}  {PROMPTS_TEST}",
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="stage 1b's freeze manifest")
    sub = ap.add_subparsers(dest="command", required=True)
    w = sub.add_parser("write")
    w.add_argument("--prompts-test-sha256", required=True)
    sub.add_parser("check")
    args = ap.parse_args(argv)
    try:
        if args.command == "write":
            print(f"freeze: wrote {write(HERE, args.prompts_test_sha256)}")
        else:
            print(f"freeze: {len(check(HERE)) - 1} files match {MANIFEST}")
    except FreezeRefused as exc:
        print(f"freeze: refused: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
