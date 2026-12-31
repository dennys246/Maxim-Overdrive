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
    head = f"# Digest numbers\n\n{lint.marker()}\nProse.\n\n| Vocabulary | Number | Value |\n|---|---|---|\n"
    return head + "\n".join(rows)


def test_it_reads_the_committed_table():
    rows = lint.digest_numbers((ROOT / lint.NUMBERS).read_text(encoding="utf-8"))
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


NO_MARKER = "no one version marker, v1 expected"
BAD_ROW = "a row it can't read, or none"


@pytest.mark.parametrize(
    ("tree", "why"),
    [
        (None, NO_MARKER),
        ("no table", NO_MARKER),
        (_table("a", "b") + "\n| `refusal` | 2 | `b` |", BAD_ROW),  # a number read twice
        (_table("a", "b") + "\n| `refusal` | two | `c` |", BAD_ROW),  # a row it can't read
        (_table("a", "b") + "\n| `refusal` | 0 | `c` |", BAD_ROW),  # numbers start at 1
        (_table("a", "b").replace("v1", "v2"), "version v2, this reader's is v1"),
        (_table("a", "b") + "\n" + lint.marker(), NO_MARKER),  # two markers
    ],
)
def test_a_tree_with_no_table_it_can_read_is_refused(tree, why):
    assert lint.check_number_ratchet(tree, _table("a", "b")) == [
        f"{lint.NUMBERS}: the base lists the digest's numbers and this tree's table can't be read ({why})"
    ]


def test_a_base_with_no_table_has_nothing_to_compare():
    assert lint.check_number_ratchet(_table("b", "a"), None) == []


@pytest.mark.parametrize(
    ("base", "why"),
    [
        ("no table", NO_MARKER),
        (_table("a") + "\n| `refusal` | 2 | `b` | new column |", BAD_ROW),
        (_table("a").replace("v1", "v2"), "version v2, this reader's is v1"),  # O296: a version it doesn't know
    ],
)
def test_a_base_table_this_reader_cannot_read_is_refused_never_passed(base, why):
    # Reviews Dt7 and Ar7: a layout change made with its reader must not switch the check off.
    assert lint.check_number_ratchet(_table("b", "a"), base) == [
        f"{lint.NUMBERS}: the base's table can't be read here ({why}), so nothing holds its numbers"
    ]
