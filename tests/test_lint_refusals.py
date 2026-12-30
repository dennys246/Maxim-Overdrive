"""The refusal codes' ratchet (scripts/lint_refusals.py; review As1 on the merge of #198 into #200): every code the
base has keeps its place, since a code's place is its number in digest member 5."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("lint_refusals", ROOT / "scripts" / "lint_refusals.py")
assert _spec is not None
assert _spec.loader is not None
lint = importlib.util.module_from_spec(_spec)
sys.modules["lint_refusals"] = lint
_spec.loader.exec_module(lint)


def _enum(*values: str) -> str:
    members = "".join(f"    {v.upper()} = {v!r}\n" for v in values)
    return f"from enum import StrEnum\n\n\nclass RefusalCode(StrEnum):\n    # a comment\n{members}\nX = 'not a code'\n"


def test_it_reads_the_real_enum_in_order_without_importing_it():
    from simcore.core.refusals import RefusalCode  # noqa: PLC0415 - the one test that holds the parse to the enum

    text = (ROOT / lint.REFUSALS).read_text()
    assert lint.refusal_codes(text) == [c.value for c in RefusalCode]


def test_it_reads_values_in_order_and_skips_what_is_not_a_member():
    assert lint.refusal_codes(_enum("a", "b", "c")) == ["a", "b", "c"]
    assert lint.refusal_codes("class RefusalCode:\n    x: int\n    Y = 1\n    Z = 'z'\n") == ["z"]


@pytest.mark.parametrize("text", ["class Other:\n    A = 'a'\n", "class RefusalCode(:\n", ""])
def test_a_text_with_no_readable_enum_has_none(text):
    assert lint.refusal_codes(text) is None


def test_appending_codes_passes():
    assert lint.check_refusal_ratchet(_enum("a", "b", "c", "d"), _enum("a", "b")) == []
    assert lint.check_refusal_ratchet(_enum("a", "b"), _enum("a", "b")) == []


def test_a_code_put_before_a_published_one_moves_it_and_is_refused():
    """The merge of #198 into #200: a branch's code put before main's renumbers main's in member 5."""
    problems = lint.check_refusal_ratchet(_enum("a", "fuel", "bindings"), _enum("a", "bindings"))
    assert len(problems) == 1
    assert "'bindings' is number 2 on the base and number 3 here" in problems[0]


def test_two_published_codes_swapped_are_both_refused():
    problems = lint.check_refusal_ratchet(_enum("b", "a"), _enum("a", "b"))
    assert [p.split(": ", 1)[1].split(";")[0] for p in problems] == [
        "refusal code 'a' is number 1 on the base and number 2 here",
        "refusal code 'b' is number 2 on the base and number 1 here",
    ]


def test_a_published_code_removed_or_renamed_is_refused():
    assert "'b' is number 2 on the base and gone here" in lint.check_refusal_ratchet(_enum("a"), _enum("a", "b"))[0]
    renamed = lint.check_refusal_ratchet(_enum("a", "bee"), _enum("a", "b"))
    assert len(renamed) == 1
    assert "'b' is number 2 on the base and gone here" in renamed[0]


def test_a_tree_that_lost_the_enum_is_refused_and_a_base_without_one_has_nothing_to_hold():
    for tree in (None, "", "class Other:\n    pass\n"):
        assert "this tree has none it can read" in lint.check_refusal_ratchet(tree, _enum("a"))[0]
    assert lint.check_refusal_ratchet(_enum("a"), None) == []
    assert lint.check_refusal_ratchet(_enum("a"), "class Other:\n    pass\n") == []
