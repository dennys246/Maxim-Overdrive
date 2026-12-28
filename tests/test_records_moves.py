"""A decision's ``moves``: a path an older record cites resolves through the ruling that moved it (records_layout §4,
O292). A decision never changes, so without this every file rename would strand the records that cite the old path.
"""

from __future__ import annotations

from typing import Any

import pytest

from tests._records import decision, lint, records, tree

OLD, NEW = "docs/old.md", "docs/new.md"
MOVE: dict[str, Any] = {"moves": [{"from": OLD, "to": NEW}]}


def _check(files: dict[str, str]) -> list[str]:
    found: list[str] = lint.check_records(files, base=None, merging=False)
    return found


def _cites_old(**over: Any) -> tuple[str, str]:
    return decision("O1", "one", **over)


def test_a_restated_path_resolves_through_the_move_that_renamed_it():
    files = tree(_cites_old(restates=[f"{OLD} §2"]), decision("O2", "two", **MOVE), (NEW, "# New\n\n## 2. Two\n"))
    assert _check(files) == []


def test_a_restated_section_is_looked_up_in_the_moved_file():
    files = tree(_cites_old(restates=[f"{OLD} §9"]), decision("O2", "two", **MOVE), (NEW, "# New\n"))
    assert any(f"restates {OLD} §9, but {OLD} has no section §9" in p for p in _check(files))


def test_an_owner_section_path_resolves_through_the_move():
    section = [{"log": "alpha", "path": OLD, "cell": "§1"}]
    files = tree(_cites_old(owner_section=section), decision("O2", "two", **MOVE), (NEW, "# New\n"))
    assert _check(files) == []


def test_without_the_move_the_old_path_is_refused():
    section = [{"log": "alpha", "path": OLD, "cell": "§1"}]
    found = _check(tree(_cites_old(owner_section=section, restates=[OLD]), (NEW, "# New\n")))
    assert any(f"owner_section's path {OLD} is no file in the tree" in p for p in found)
    assert any(f"restates {OLD}, which is neither a decision id nor a repository path" in p for p in found)


def test_moves_chain_through_two_renames():
    later: dict[str, Any] = {"moves": [{"from": NEW, "to": "docs/newest.md"}]}
    files = tree(
        _cites_old(restates=[OLD]),
        decision("O2", "two", **MOVE),
        decision("O3", "three", **later),
        ("docs/newest.md", "# Newest\n"),
    )
    assert _check(files) == []


def test_a_cycle_of_moves_ends_and_is_refused_as_no_file():
    back: dict[str, Any] = {"moves": [{"from": NEW, "to": OLD}]}
    files = tree(_cites_old(restates=[OLD]), decision("O2", "two", **MOVE), decision("O3", "three", **back))
    found = _check(files)
    assert any("neither a decision id nor a repository path" in p for p in found)


@pytest.mark.parametrize(
    ("present", "match"),
    [
        ({OLD: "# Old\n", NEW: "# New\n"}, f"moves {OLD} to {NEW}, but {OLD} is still in the tree"),
        ({}, f"moves {OLD} to {NEW}, but {NEW} is no file in the tree"),
    ],
)
def test_a_move_that_did_not_happen_is_refused(present, match):
    files = tree(decision("O2", "two", **MOVE), *present.items())
    assert any(match in p for p in _check(files)), _check(files)


def test_the_moves_field_round_trips_and_defaults_to_none():
    rel, text = decision("O2", "two", **MOVE)
    (record,), problems = records.load_records({rel: text})
    assert problems == []
    assert record.maps("moves") == ({"from": OLD, "to": NEW},)
    assert records.record_text(record) == text
    rel, text = decision("O3", "three")
    (bare,), _ = records.load_records({rel: text})
    assert bare.maps("moves") == ()
