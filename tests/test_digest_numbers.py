"""The committed table of the refusal and failure-reason numbers digest member 5 writes (scripts/digest_numbers.py;
review As1, O296): it is the code's numbering, byte for byte, so a renumbering can't reach the digest without changing
it."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

from simcore.core.lines import FAILURE_REASONS
from simcore.core.tick_digest import REFUSAL_NUMBER

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


lint = _load("lint_digest_numbers")  # first: the generator imports its marker
numbers = _load("digest_numbers")


def test_the_committed_table_is_the_digests_numbering():
    # Regenerate with: PYTHONPATH=src python scripts/digest_numbers.py > docs/generated/digest_numbers.md
    assert (ROOT / numbers.ARTIFACT).read_bytes() == numbers.render().encode()


def test_a_refusal_number_swapped_in_the_digest_changes_the_table(monkeypatch):
    # Review Ar1: the order of RefusalCode is only an input; the number the digest writes is what the table holds.
    swapped = dict(REFUSAL_NUMBER)
    a, b = list(swapped)[:2]
    swapped[a], swapped[b] = swapped[b], swapped[a]
    monkeypatch.setattr("simcore.core.tick_digest.REFUSAL_NUMBER", swapped)
    assert numbers.render() != (ROOT / numbers.ARTIFACT).read_text(encoding="utf-8")  # Dt9: never the locale's


def test_a_failure_reason_moved_changes_the_table(monkeypatch):
    # Review Ar2 and Wi1: member 5 numbers failure reasons by place too.
    first, second, *rest = FAILURE_REASONS
    monkeypatch.setattr("simcore.core.lines.FAILURE_REASONS", (second, first, *rest))
    assert numbers.render() != (ROOT / numbers.ARTIFACT).read_text(encoding="utf-8")


def test_a_failure_reason_renumbered_in_the_digest_changes_the_table(monkeypatch):
    # Review Ex6: the number the digest writes is reason_number, not the reason's place in FAILURE_REASONS.
    swap = {"hung": 2, "crashed": 1}
    renumbered = property(lambda self: swap.get(self.reason, FAILURE_REASONS.index(self.reason) + 1))
    monkeypatch.setattr("simcore.core.lines.AgentFailed.reason_number", renumbered)
    assert numbers.render() != (ROOT / numbers.ARTIFACT).read_text(encoding="utf-8")


def test_the_table_reads_back_as_every_number_the_digest_writes():
    rows = lint.digest_numbers(numbers.render())
    assert rows is not None
    assert {n: v for (vocab, n), v in rows.items() if vocab == "refusal"} == {
        n: code.value for code, n in REFUSAL_NUMBER.items()
    }
    assert [v for (vocab, _), v in sorted(rows.items()) if vocab == "failure_reason"] == list(FAILURE_REASONS)
