"""scripts/lint_ids.py: record ids two branches may not share, and lesson citations that must resolve."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


_load("records_fields")  # records imports it by name


_load("records")  # lint_ids reads the record files through it
ids = _load("lint_ids")
repo = _load("lint_repo")


def _front(**fields: object) -> str:
    return "---\n" + "".join(f"{k}: {v}\n" for k, v in {"version": 1, **fields}.items()) + "---\n"


def _decision(log: str, ident: str, slug: str, *, also_in: str = "[]") -> tuple[str, str]:
    """A decision record in ``log``'s directory (records_layout §3, §4)."""
    name = f"{slug}.md" if ident == slug else f"{ident}-{slug}.md"
    text = _front(id=ident, slug=slug, title="A ruling.", date='"2026-11-20"', who="owner", owner_section="[]",
                  also_in=also_in) + "**A ruling.**\n"  # fmt: skip
    return f"docs/design/decisions/{log}/{name}", text


def _lesson(n: int, slug: str) -> tuple[str, str]:
    text = _front(id=n, slug=slug, title=slug.capitalize(), date='"2026-11-01"', section="World and physics",
                  amended="[]") + "Text.\n"  # fmt: skip
    return f"docs/lessons/{n}-{slug}.md", text


LESSON_FILES = dict([_lesson(1, "one"), _lesson(2, "two")])


def test_one_id_in_two_logs_is_a_collision() -> None:
    files = dict([_decision("a", "O9", "x"), _decision("b", "O9", "y")])
    problems = ids.check_decisions(files)
    assert len(problems) == 1
    assert "decisions id O9 is held by 2 records" in problems[0]
    assert "docs/design/decisions/a/O9-x.md" in problems[0]
    assert "docs/design/decisions/b/O9-y.md" in problems[0]
    assert "the one merged second runs `scripts/records.py renumber O9=<next free id>`" in problems[0]


def test_a_cross_listed_decision_is_one_record() -> None:
    assert ids.check_decisions(dict([_decision("a", "O3", "x", also_in="[b]")])) == []


def test_a_prefix_is_one_family_across_designs() -> None:
    files = dict([_decision("sem", "D21", "x"), _decision("world", "D21", "y")])
    assert len(ids.check_decisions(files)) == 1


def test_slug_ids_are_held_by_their_path_not_across_logs() -> None:
    files = dict([_decision("a", "ruled-1", "ruled-1"), _decision("b", "ruled-1", "ruled-1")])
    assert ids.check_decisions(files) == []


def test_a_hyphenated_id_is_a_record_of_its_own_family() -> None:
    files = dict([_decision("a", "PH2-S2", "x"), _decision("b", "PH2-S2", "y"), _decision("b", "S2", "z")])
    problems = ids.check_decisions(files)
    assert len(problems) == 1
    assert "PH2-S2 is held by 2 records" in problems[0]


def test_files_outside_the_decision_directories_are_not_read() -> None:
    path, text = _decision("a", "O9", "x")
    assert ids.check_decisions({"docs/design/other/O9-x.md": text, "docs/design/decisions/O9-x.md": text}) == []
    assert ids.check_decisions({path: text, "docs/design/decisions/a.md": "| O9 | generated |\n"}) == []


def test_a_roadmap_item_taken_twice_fails() -> None:
    roadmap = "| Id | Item |\n|---|---|\n| OD-I13 | a |\n| `OD-I13` | b |\n| OD-I14 | c |\n| OD-A13 | d |\n"
    assert ids.check_roadmap_ids({ids.ROADMAP: roadmap}) == [
        f"{ids.ROADMAP}: item OD-I13 is defined 2 times (lines 3, 4): two branches took the same id; the one merged "
        "second renumbers its own item and its own citations"
    ]


def test_a_roadmap_cell_that_only_mentions_an_item_is_not_an_item() -> None:
    roadmap = "| Id | Item |\n|---|---|\n| OD-I13 | a |\n| see OD-I13 | b |\n| OD-I13, OD-I14 | c |\nOD-I13 prose\n"
    assert ids.check_roadmap_ids({ids.ROADMAP: roadmap}) == []
    assert ids.check_roadmap_ids({}) == []



def test_two_lessons_with_one_number_fail() -> None:
    problems = ids.check_lessons({**LESSON_FILES, **dict([_lesson(2, "another")])})
    assert len(problems) == 1
    assert "lessons id 2 is held by 2 records (docs/lessons/2-another.md, docs/lessons/2-two.md)" in problems[0]


@pytest.mark.parametrize(
    ("text", "missing"),
    [
        ("see lesson 7", [7]),
        ("Lesson 7 says", [7]),
        ("lessons 1 and 7", [7]),
        ("lessons 1, 2 and 7", [7]),
        ("lessons 1\u20137", [7]),
        ("lessons 1 to 7", [7]),
        ("lesson §7", [7]),
        ("lessons 1 and §7", [7]),
        ("`lessons_maxim_in_games.md` §7", [7]),
        ("lessons_maxim_in_games.md §7", [7]),
        ("lesson\n7", [7]),
        ("`lessons_maxim_in_games.md` 7", [7]),
        ("`lessons_maxim_in_games.md::7`", [7]),
        ("`lessons_maxim_in_games.md` §1, §7", [7]),
        ("lessons_maxim_in_games.md §1 and §7", [7]),
    ],
)
def test_every_citation_spelling_of_a_missing_lesson_fails(text: str, missing: list[int]) -> None:
    files = {**LESSON_FILES, "docs/x.md": text}
    problems = ids.check_lessons(files)
    assert [p.split("cites lesson ")[1].split(",")[0] for p in problems] == [str(n) for n in missing]
    assert problems[0].startswith("docs/x.md:1:")


def test_a_finding_names_the_line_of_its_citation() -> None:
    problems = ids.check_lessons({**LESSON_FILES, "docs/x.md": "a\nb\nsee lesson 7\n"})
    assert [p.split(" cites")[0] for p in problems] == ["docs/x.md:3:"]


@pytest.mark.parametrize("text", ["lesson 1, 2026-11-20", "lesson 2 to 2026", "lessons 1 and 2, 12345 cells"])
def test_a_four_digit_number_after_a_separator_ends_the_list(text: str) -> None:
    assert ids.check_lessons({**LESSON_FILES, "docs/x.md": text}) == []


def test_a_citation_never_crosses_a_blank_line() -> None:
    assert ids.check_lessons({**LESSON_FILES, "docs/x.md": "the lessons\n\n7 of them"}) == []


def test_citations_of_existing_lessons_pass() -> None:
    assert ids.check_lessons({**LESSON_FILES, "docs/x.md": "lesson 1, lessons 1 and 2, lesson §2"}) == []


def test_a_test_reason_string_is_read_and_other_strings_are_not() -> None:
    source = (
        "import pytest\n\n\n"
        '@pytest.mark.xfail(strict=True, raises=AssertionError, reason="lesson 9 says")\n'
        "def test_a() -> None:\n"
        '    note = "lesson 8"\n'
        '    pytest.raises(ValueError, match="lesson 7")\n'
    )
    problems = ids.check_lessons({**LESSON_FILES, "tests/test_a.py": source})
    assert len(problems) == 1
    assert "cites lesson 9" in problems[0]
    assert "tests/test_a.py:4:" in problems[0]


def test_a_test_with_a_syntax_error_fails_loudly() -> None:
    with pytest.raises(SyntaxError):
        ids.check_lessons({**LESSON_FILES, "tests/test_a.py": "def (:\n"})


def test_frozen_files_are_never_read() -> None:
    manifest = "# frozen\nabc123  arms.yaml\ndef456  weights:S:repo@rev:file.gguf\n"
    files = {
        **LESSON_FILES,
        "spikes/x/freeze.sha256": manifest,
        "docs/frozen.md": "lesson 9",
        "spikes/x/arms.yaml": "lesson 9",
    }
    assert ids.frozen_files(files) == {"spikes/x/arms.yaml"}
    assert len(ids.check_lessons(files)) == 1  # the docs file still counts
    files["spikes/x/freeze.sha256"] = manifest + "0  ../../docs/frozen.md\n"
    assert "docs/frozen.md" in ids.frozen_files(files)
    assert ids.check_lessons(files) == []  # frozen, so its citation is never read


def test_a_markdown_file_outside_docs_is_not_read() -> None:
    assert ids.check_lessons({**LESSON_FILES, "spikes/notes.md": "lesson 9"}) == []


def test_without_lesson_records_every_citation_is_a_finding() -> None:
    problems = ids.check_lessons({"docs/a.md": "nothing", "docs/x.md": "x\nlesson 9 and lesson 4"})
    assert [p.split(",")[0] for p in problems] == [
        "docs/x.md:2: cites lesson 9", "docs/x.md:2: cites lesson 4"
    ]  # fmt: skip


def test_a_tree_with_no_lessons_and_no_citation_has_nothing_to_check() -> None:
    assert ids.check_lessons({"docs/x.md": "no citation here"}) == []


def test_check_ids_reports_every_family() -> None:
    files = {
        **LESSON_FILES,
        ids.ROADMAP: "| OD-I1 | a |\n| OD-I1 | b |\n",
        "docs/x.md": "lesson 9",
        **dict([_decision("a", "O9", "x"), _decision("b", "O9", "y")]),
    }
    assert len(ids.check_ids(files)) == 3


def test_the_real_tree_has_no_collision_and_no_dangling_citation() -> None:
    assert ids.check_ids(repo.tracked_text_files(ROOT)) == []
