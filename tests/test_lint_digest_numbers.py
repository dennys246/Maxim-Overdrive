"""The digest numbers' ratchet (scripts/lint_digest_numbers.py; review As1 on the merge of #198 into #200, the owner's
ruling (b)): every row of the base's table keeps its number and value, since that number is what digest member 5
writes."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("lint_digest_numbers", ROOT / "scripts" / "lint_digest_numbers.py")
assert _spec is not None
assert _spec.loader is not None
lint = importlib.util.module_from_spec(_spec)
sys.modules["lint_digest_numbers"] = lint
_spec.loader.exec_module(lint)


def _table(*refusals: str, reasons: tuple[str, ...] = ("hung", "crashed")) -> str:
    rows = [f"| `refusal` | {n} | `{v}` |" for n, v in enumerate(refusals, start=1)]
    rows += [f"| `failure_reason` | {n} | `{v}` |" for n, v in enumerate(reasons, start=1)]
    head = "# Digest numbers (generated)\n\nProse.\n\n| Vocabulary | Number | Value |\n|---|---|---|\n"
    return head + "\n".join(rows)


def test_it_reads_the_committed_table():
    rows = lint.digest_numbers((ROOT / lint.NUMBERS).read_text())
    assert rows is not None
    assert rows[("refusal", 1)] == "bad_json"
    assert rows[("failure_reason", 1)] == "hung"


def test_appending_to_any_vocabulary_passes():
    base = _table("a", "b")
    assert lint.check_number_ratchet(_table("a", "b", "fuel"), base) == []
    assert lint.check_number_ratchet(_table("a", "b", reasons=("hung", "crashed", "late")), base) == []


def test_a_value_put_before_a_published_one_is_refused():
    problems = lint.check_number_ratchet(_table("a", "fuel", "b"), _table("a", "b"))
    assert problems == [
        f"{lint.NUMBERS}: refusal 'b' is number 2 on the base and number 3 here; a published number keeps its value, "
        "and a new value takes a number after the base's"
    ]


def test_a_swap_is_refused_for_both_values_in_each_vocabulary():
    assert len(lint.check_number_ratchet(_table("b", "a"), _table("a", "b"))) == 2
    moved = lint.check_number_ratchet(_table("a", "b", reasons=("crashed", "hung")), _table("a", "b"))
    assert [p.split(" is ")[0] for p in moved] == [
        f"{lint.NUMBERS}: failure_reason 'hung'",
        f"{lint.NUMBERS}: failure_reason 'crashed'",
    ]


@pytest.mark.parametrize("tree", [_table("a"), _table("a", "c")])
def test_a_removed_or_renamed_value_is_gone(tree):
    assert "'b' is number 2 on the base and gone here" in lint.check_number_ratchet(tree, _table("a", "b"))[0]


def test_a_lost_vocabulary_is_refused():
    assert len(lint.check_number_ratchet(_table("a", "b", reasons=()), _table("a", "b"))) == 2


@pytest.mark.parametrize(
    "tree",
    [
        None,
        "no table",
        _table("a", "b") + "\n| `refusal` | 2 | `b` |",  # a number read twice
        _table("a", "b") + "\n| `refusal` | two | `c` |",  # a row it can't read
        _table("a", "b") + "\n| `refusal` | 0 | `c` |",  # numbers start at 1
    ],
)
def test_a_tree_with_no_table_it_can_read_is_refused(tree):
    assert lint.check_number_ratchet(tree, _table("a", "b")) == [
        f"{lint.NUMBERS}: the base lists the digest's numbers and this tree has no table it can read"
    ]


@pytest.mark.parametrize("base", [None, "no table", "| `refusal` | x | `a` |"])
def test_a_base_with_no_table_it_can_read_has_nothing_to_compare(base):
    assert lint.check_number_ratchet(_table("b", "a"), base) == []
