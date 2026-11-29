"""The record format, its checks and the migration's round trip (``docs/design/records_layout.md`` §4 to §8, §9 R1, R2).

Each refusal has its own test, and each was proven by deleting the check it names (the commit says which). The round
trip runs over a committed copy of today's four files (``tests/fixtures/records/today/``, at ``a5cf4bd``).
"""

from __future__ import annotations

import ast
import locale
import re
from typing import Any

import pytest
import yaml
from hypothesis import given
from hypothesis import strategies as st

from simcore.adapters.loaders import MAX_FILE_BYTES, read_yaml, read_yaml_text
from simcore.core.refusals import RefusalCode, Refused
from tests._gitutil import git
from tests._records import (
    ROOT,
    _fields,
    backlog_row,
    decision,
    front,
    gap,
    hands,
    index,
    lesson,
    lint,
    lint_ids,
    migrate,
    records,
    rtree,
    tree,
)
from tests._records import _load as _load_script

TODAY = ROOT / "tests/fixtures/records/today"
TODAY_FILES = ("docs/lessons_maxim_in_games.md", "docs/known_gaps.md", "docs/standards_backlog.md")
HAND = ROOT / "scripts/records_hand.yaml"  # the committed hand file; the fixtures are its tree, a5cf4bd


def _base(files: dict[str, str]) -> Any:
    return lint.Base(files)


def _check(files: dict[str, str], base: dict[str, str] | None = None, *, merging: bool = False) -> list[str]:
    found: list[str] = lint.check_records(files, base=None if base is None else _base(base), merging=merging)
    return found


# -- the loaders' text-level entry point (§4, §7) -----------------------------------------------------------------


@pytest.mark.parametrize(
    ("text", "code"),
    [
        ("a: [1\n", RefusalCode.BAD_SHAPE),
        ("a: 1\na: 2\n", RefusalCode.DUPLICATE_KEY),
        ("a: !!int x\n", RefusalCode.BAD_SHAPE),
        ("a: 2026-02-30\n", RefusalCode.BAD_SHAPE),
        ("[" * 5000, RefusalCode.OVER_BUDGET),
    ],
)
def test_read_yaml_text_refuses_what_the_file_gate_refuses(text, code):
    with pytest.raises(Refused, match=r"^front matter: ") as caught:
        read_yaml_text(text, "front matter")
    assert caught.value.code == code


def test_read_yaml_text_refuses_text_that_is_not_a_str_or_is_too_large():
    with pytest.raises(Refused) as caught:
        read_yaml_text(b"a: 1", "x")  # type: ignore[arg-type]
    assert caught.value.code == RefusalCode.BAD_SHAPE
    with pytest.raises(Refused) as caught:
        read_yaml_text("a" * (MAX_FILE_BYTES + 1), "x")
    assert caught.value.code == RefusalCode.OVER_BUDGET


def test_read_yaml_reads_through_the_text_entry_point_and_names_the_file(tmp_path):
    path = tmp_path / "x.yaml"
    path.write_text("a: 1\na: 2\n")
    with pytest.raises(Refused, match=r"x\.yaml: repeated key"):
        read_yaml(path)
    assert read_yaml_text("a: 1\n", "x") == {"a": 1}


# -- read_record: the one reader (§3, §4) --------------------------------------------------------------------------


def test_a_body_holding_dashes_reads_back_whole():
    rel, text = lesson(3, "conserve", body="Before.\n---\nAfter.\n---\n")
    assert records.read_record(rel, text).body == "Before.\n---\nAfter.\n---\n"


@pytest.mark.parametrize(
    ("change", "match"),
    [
        (lambda t: t.replace("'2026-11-20'", "2026-11-20"), "quoted"),
        (lambda t: t.replace("version: 1", "version: 2"), "version must be 1"),
        (lambda t: t.replace("version: 1", "version: 1\nflavour: x"), "flavour"),
        (lambda t: t.replace("version: 1", "version: 1\nversion: 1"), "repeated key"),
        (lambda t: "\n" + t, "begins with a line"),
        (lambda t: t.replace("---\nText", "Text"), "never ends"),
        (lambda t: t.replace("slug: conserve", "slug: other"), "name the file"),
    ],
)
def test_the_reader_refuses_a_malformed_record(change, match):
    rel, text = lesson(3, "conserve")
    with pytest.raises(Refused, match=match):
        records.read_record(rel, change(text))


def test_a_gap_whose_id_is_not_its_slug_is_refused():
    rel, text = gap("a-gap")
    with pytest.raises(Refused, match="id is its slug"):
        records.read_record("docs/known_gaps/a-gap.md", text.replace("id: a-gap", "id: other-gap"))
    assert records.read_record(rel, text).id == "a-gap"


def test_a_slug_id_makes_a_valid_file_name():
    rel, text = decision("d26-to-d28", "d26-to-d28", log="tile_and_client", restates=["CLAUDE.md"])
    assert rel == "docs/design/decisions/tile_and_client/d26-to-d28.md"
    assert records.read_record(rel, text).log == "tile_and_client"


def test_a_path_outside_the_record_directories_is_not_a_record():
    for rel in ("docs/lessons/_header.md", "docs/design/decisions/alpha.md", "docs/lessons/x/1-a.md", "docs/a.md"):
        assert records.family_of(rel) is None
        with pytest.raises(Refused, match="not in a record directory"):
            records.read_record(rel, "")


def _valid(family: str) -> tuple[str, str]:
    return {"lessons": lesson(3, "conserve"), "decisions": decision("O1", "one"), "gaps": gap("a-gap"),
            "backlog": backlog_row(1, "a-rule")}[family]  # fmt: skip


@pytest.mark.parametrize("family", [f.name for f in records.FAMILIES])
def test_every_field_refuses_each_value_its_converter_lists(family):
    rel, text = _valid(family)
    head, _body = records.split_record(rel, text)
    doc = yaml.safe_load(head)
    fmt = records.BY_NAME[family].format
    tried = 0
    for f in fmt.schema.fields:
        for bad, _code in f.convert.bad:
            raw = {**doc, f.name: bad}
            with pytest.raises(Refused):
                fmt.read(raw, rel)
            tried += 1
    assert tried >= 3 * len(fmt.schema.fields)  # every field contributes refusals


@given(
    title=st.text(st.characters(codec="utf-8", exclude_categories=("Cs", "Cc", "Zl", "Zp")), min_size=1, max_size=80)
    .map(str.strip)
    .filter(lambda t: bool(t) and not set(t) & set(_fields.NOT_IN_A_LINE)),
    body=st.text(max_size=300),
)  # fmt: skip
def test_record_text_is_the_readers_inverse(title, body):
    rel, text = lesson(7, "seven", body=body, title=title)
    record = records.read_record(rel, text)
    assert records.read_record(rel, records.record_text(record)) == record


# -- generated files (§6) --------------------------------------------------------------------------------------------


def _sample() -> dict[str, str]:
    return tree(
        lesson(1, "one"),
        lesson(2, "two", section="Time"),
        decision("O1", "one"),
        decision("O2", "two", supersedes=["O1"]),
        decision("O3", "three", also_in=["beta"]),
        gap("a-gap"),
        backlog_row(1, "a-rule"),
    )


def test_status_is_derived_from_the_later_ruling():
    files = _sample()
    assert (
        "| O1 | **A ruling.** Its text. | owner, 2026-11-20 | §1 | superseded by O2 |"
        in files["docs/design/decisions/alpha.md"]
    )
    assert (
        "| O3 | **A ruling.** Its text. | owner, 2026-11-20 | §1 | live; also in `decisions/beta.md` |"
        in files["docs/design/decisions/alpha.md"]
    )
    assert (  # beta's own owner section, none here, never alpha's bare "§1" (owner's ruling on W3, 2026-11-28)
        "| O3 | **A ruling.** Its text. | owner, 2026-11-20 | — | live; also in `decisions/alpha.md` |"
        in files["docs/design/decisions/beta.md"]
    )
    assert files["docs/generated/decisions_index.md"].startswith("<!-- Generated by `scripts/records.py index`")


def test_generation_is_byte_identical_in_other_locales():
    first = _sample()
    was = locale.setlocale(locale.LC_ALL)  # the process's locale, restored whatever happens: open() reads by it
    try:
        for name in ("C", "C.UTF-8", "en_US.UTF-8", "de_DE.UTF-8", "tr_TR.UTF-8"):
            try:
                locale.setlocale(locale.LC_ALL, name)
            except locale.Error:  # not installed on this machine; the others still run
                continue
            assert _sample() == first
    finally:
        locale.setlocale(locale.LC_ALL, was)


GENERATORS = ("records.py", "records_index.py")
# What generation may never read (§6): a clock, a locale, the environment, the process. Time zones are covered by
# construction: nothing here can read one (the tests may not touch the clock either, test_determinism).
FORBIDDEN = ("import time", "from time", "datetime.now", "datetime.today", "date.today", "import locale",
             "from locale", "os.environ", "getenv", "platform", "getpid")  # fmt: skip


def test_generation_reads_no_clock_locale_or_environment():
    for name in GENERATORS:
        source = (ROOT / "scripts" / name).read_text(encoding="utf-8")
        tree = ast.parse(source)
        body = "\n".join(
            ast.get_source_segment(source, node) or ""
            for node in tree.body
            if not (isinstance(node, ast.If) and "__main__" in (ast.get_source_segment(source, node.test) or ""))
        )  # the command line's entry point hands the environment to git, never to generation
        assert [f for f in FORBIDDEN if f in body] == [], name


def test_an_edit_inside_an_existing_entry_is_a_hand_edit_not_a_stale_file():
    files = _sample()
    files["docs/standards_backlog.md"] = files["docs/standards_backlog.md"].replace("The check.", "Edited.")
    (finding,) = _check(files)
    assert "it holds '| B1 | A rule | Edited. | step 9 | open |', which no record generates: a hand edit" in finding


def test_a_generated_file_that_is_only_stale_says_to_run_index():
    files = _sample()
    rel, text = backlog_row(1, "a-rule", body="A new check.\n")
    assert _check({**files, rel: text}, files) == [  # the old line is the base's: stale, not a hand edit
        "docs/standards_backlog.md differs from its regeneration: it is stale: run `scripts/records.py index`"
    ]


def test_a_line_the_base_generated_is_stale_not_a_hand_edit():
    base = _sample()
    branch = {k: v for k, v in base.items() if k != "docs/known_gaps/a-gap.md"}  # a deleted gap, not regenerated
    (finding,) = _check(branch, base)
    assert finding.endswith("it is stale: run `scripts/records.py index`")


def test_a_generated_file_holding_an_entry_no_record_holds_names_migrate_branch():
    files = _sample()
    files["docs/design/decisions/alpha.md"] += "| O9 | **Hand-made.** | owner, 2026-11-20 | — | live |\n"
    (finding,) = _check(files)
    assert "'| O9 | **Hand-made.** | owner, 2026-11-20 | — | live |', which no record generates" in finding
    assert "migrate-branch <branch> --into" in finding


def test_a_missing_generated_file_is_a_finding():
    files = _sample()
    del files["docs/known_gaps.md"]
    assert _check(files) == ["docs/known_gaps.md is missing: run `scripts/records.py index`"]


def test_records_with_no_header_are_a_finding():
    files = tree(lesson(1, "one"), generated=False)
    del files["docs/lessons/_header.md"]
    assert any("holds records but no _header.md" in p for p in _check(files))


# -- changes against the base (§4, §5) -----------------------------------------------------------------------------


def _changed(item: tuple[str, str], new_text: str) -> tuple[dict[str, str], dict[str, str]]:
    base = tree(item, lesson(9, "nine"))
    return base, tree((item[0], new_text), lesson(9, "nine"))


@pytest.mark.parametrize(
    ("item", "edit", "match"),
    [
        (decision("O1", "one"), lambda t: t.replace("Its text.", "New text."), "a decision never changes"),
        (lesson(1, "one"), lambda t: t.replace("Text.", "New."), "without a new amended entry"),
        (lesson(1, "one"), lambda t: t.replace("'2026-11-20'\nsection", "'2026-11-21'\nsection"), "only its body"),
        (backlog_row(1, "a-rule"), lambda t: t.replace("rule: A rule", "rule: Another"), "only its body, lands_with"),
    ],
)
def test_a_change_section_4_doesnt_allow_is_refused(item, edit, match):
    base, branch = _changed(item, edit(item[1]))
    assert any(match in p for p in _check(branch, base)), _check(branch, base)


def test_a_lesson_change_with_a_new_amended_entry_is_allowed_and_its_trail_only_grows():
    rel, old = lesson(1, "one", amended=({"date": "2026-11-21", "why": "a fix"},))
    new = old.replace("Text.", "New.").replace("why: a fix", "why: a fix\n- date: '2026-11-22'\n  why: reworded")
    base, branch = _changed((rel, old), new)
    assert _check(branch, base) == []
    cut = new.replace("- date: '2026-11-21'\n  why: a fix\n", "")
    base, branch = _changed((rel, old), cut)
    assert any("only grows" in p for p in _check(branch, base))


D = "The check, now done for one family."  # a body that states no status: the field is its one owner (§4)


def test_allowed_changes_pass():
    for item, edit in (
        (backlog_row(1, "a"), lambda t: t.replace("status: open", "status: done in part").replace("The check.", D)),
        (gap("a-gap"), lambda t: t.replace("It is measured.", "It is measured again.")),
    ):  # fmt: skip
        base, branch = _changed(item, edit(item[1]))
        assert _check(branch, base) == []


@pytest.mark.parametrize("item", [decision("O1", "one"), lesson(1, "one"), backlog_row(1, "a-rule")])
def test_a_record_other_than_a_gap_is_never_deleted(item):
    base = tree(item, lesson(9, "nine"))
    assert any("is never deleted" in p for p in _check(tree(lesson(9, "nine")), base))


def test_a_gap_may_be_deleted():
    base = tree(gap("a-gap"), lesson(9, "nine"))
    assert _check(tree(lesson(9, "nine")), base) == []


def test_unknown_is_the_migrations_alone_and_legacy_is_gone():
    base = tree(lesson(9, "nine"))
    assert _check(tree(lesson(9, "nine"), lesson(10, "ten", date="unknown")), {}) == []  # at the migration
    found = _check(tree(lesson(9, "nine"), lesson(10, "ten", date="unknown")), base)
    assert any("date is unknown, but only a migrated record may hold unknown" in p for p in found)
    rel, text = lesson(10, "ten", legacy={"heading_tail": ", x"})  # the presentation commit removed legacy (§8)
    with pytest.raises(Refused, match="legacy"):
        records.read_record(rel, text)


def test_a_duplicates_rename_is_allowed_only_while_the_base_holds_two():
    two = tree(decision("O1", "one"), decision("O1", "uno", log="beta"))
    renamed = tree(decision("O1", "one"), decision("O2", "uno", log="beta"))
    assert not any("never deleted" in p for p in _check(renamed, two))
    one = tree(decision("O1", "one"))
    assert any("never deleted" in p for p in _check(tree(decision("O2", "one")), one))


def test_the_change_check_refuses_during_an_uncommitted_merge():
    files = _sample()
    assert _check(files, files, merging=True)[-1].startswith("records: the change check refuses to run during")


# -- one owner per fact (§4) ---------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("check", "lands_with", "stated"),
    [
        ("The check.", "open", ("open", None)),
        ("The check.", "open; trigger: x", ("open", None)),
        ("The check.", "**done** (first green run at x)", ("done", "first green run at x")),
        ("The check.", "**done in part** (`a`): more", ("done in part", "`a`")),
        ("**done** for enumerations (phase1/b): still review's", "`phase1/b`", ("done in part", "phase1/b")),
        ("**done**: all of it.", "`phase1/c`", ("done", "`phase1/c`")),
        ("The check.", "Phase 1 step 5a", ("unknown", None)),
        ("(1) done; (2) open.", None, ("unknown", None)),
    ],
)
def test_a_backlog_rows_prose_states_its_status_one_way(check, lands_with, stated):
    assert records.stated_status(check, lands_with) == stated


# -- citations under docs/maxim_upstream/ (§5) -------------------------------------------------------------------------


def test_an_upstream_draft_may_cite_only_a_lesson_on_the_base():
    base = tree(lesson(9, "nine"), ("docs/maxim_upstream/a.md", "See lesson 9.\n"))
    branch = tree(lesson(9, "nine"), lesson(10, "ten"), ("docs/maxim_upstream/a.md", "See lesson 9 and lesson 10.\n"))
    (finding,) = _check(branch, base)
    assert finding.startswith("docs/maxim_upstream/a.md:1: cites lesson 10, which is not on the base")


# -- relations (§4, §7) ---------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("over", "match"),
    [
        ({"amends": ["O9"]}, "amends names O9, which no decision record holds"),
        ({"restates": ["docs/nowhere.md"]}, "neither a decision id nor a repository path"),
        ({"restates": ["docs/a.md §4"]}, "has no section §4"),
        ({"amended_by_external": [{"path": "docs/a.md", "ruling": "7"}]}, "ruling 7 of docs/a.md, which doesn't exist"),
    ],
)
def test_a_relation_naming_nothing_is_refused(over, match):
    files = tree(decision("O1", "one", **over), ("docs/a.md", "# A\n\n## 3. Three\n\n| 6 | x |\n"))
    assert any(match in p for p in _check(files)), _check(files)


def test_relations_naming_what_exists_pass():
    over: dict[str, Any] = {
        "amends": ["O2"],
        "restates": ["docs/a.md §3"],
        "amended_by_external": [{"path": "docs/a.md", "ruling": "6"}],
    }
    files = tree(
        decision("O1", "one", **over), decision("O2", "two"), ("docs/a.md", "# A\n\n## 3. Three\n\n| 6 | x |\n")
    )
    assert _check(files) == []


def test_a_cycle_among_relations_is_refused():
    files = tree(decision("O1", "one", amends=["O2"]), decision("O2", "two", supersedes=["O1"]))
    assert "decision O1 reaches itself through its relations" in _check(files)


def test_a_record_over_its_familys_budget_is_refused():
    files = tree(lesson(1, "one", body="word " * 501 + "\n"))
    assert any("501 words; a lesson record's budget is 500" in p for p in _check(files))


# -- ids and citations, read from the records (§5, §7) ----------------------------------------------------------------


def test_two_records_with_one_id_are_a_duplicate_naming_both():
    files = tree(decision("O1", "one"), decision("O1", "uno", log="beta"), lesson(4, "a"), lesson(4, "b"))
    found = lint_ids.check_ids(files)
    assert any(
        "decisions id O1 is held by 2 records" in p and "beta/O1-uno.md" in p and "renumber O1=" in p for p in found
    )
    assert any("lessons id 4 is held by 2 records" in p for p in found)


def test_slug_ids_repeat_across_logs_without_a_duplicate():
    files = tree(decision("the-split", "the-split"), decision("the-split", "the-split", log="beta"))
    assert lint_ids.check_decisions(files) == []


SPELLINGS = (
    "lesson 3", "Lesson 3", "lessons 3 and 4", "lessons 3, 4 and 5", "lessons 3\u20135", "lessons 3 to 5",
    "lesson §3", "`lessons_maxim_in_games.md` §3", "lessons_maxim_in_games.md::3", "lessons_maxim_in_games.md §3, §4",
)  # fmt: skip


@pytest.mark.parametrize("spelling", SPELLINGS)
def test_lesson_citations_in_every_spelling_resolve_against_the_records(spelling):
    lessons = [lesson(n, f"l{n}") for n in (3, 4, 5)]
    assert lint_ids.check_lessons(tree(*lessons, ("docs/a.md", f"As {spelling} says.\n"))) == []
    missing = tree(*lessons[1:], lesson(6, "l6"), ("docs/a.md", f"As {spelling} says.\n"))
    assert any("cites lesson 3, which no lesson has" in p for p in lint_ids.check_lessons(missing))


def test_a_tests_reason_string_cites_against_the_records_too():
    marker = '@pytest.mark.xfail(strict=True, reason="lesson 8", raises=AssertionError)'
    test = f"import pytest\n\n{marker}\ndef test_x():\n    pass\n"
    assert any("cites lesson 8" in p for p in lint_ids.check_lessons(tree(lesson(3, "l3"), ("tests/test_x.py", test))))


def test_lint_guards_reads_backlog_ids_from_the_tracked_records(tmp_path):
    """A7: from the files mapping every check reads, never by globbing disk, so a stray file on disk counts nowhere."""
    guards = _load_script("lint_guards")
    files = dict((backlog_row(1, "a"), backlog_row(1, "b"), backlog_row(2, "c")))
    (tmp_path / "docs/standards_backlog").mkdir(parents=True)
    (tmp_path / "docs/standards_backlog/B9-stray.md").write_text(backlog_row(9, "stray")[1])
    assert sorted(guards.backlog_numbers(files)) == [1, 1, 2]
    problems, _, _ = guards.check_guards("## Engineering standards\n\n- **A rule.** Guard: B2\n", files, tmp_path)
    assert any(
        "B1 is defined 2 times: the branch merged second runs `scripts/records.py renumber B1=" in p for p in problems
    )


# -- stage 1 of the migration, on a copy of today's four files (§8, §9 R2) ------------------------------------------


def _today() -> dict[str, str]:
    return {p.relative_to(TODAY).as_posix(): p.read_text(encoding="utf-8") for p in sorted(TODAY.rglob("*.md"))}


def _migrated() -> Any:
    return migrate.migrate(_today(), hands.load_hand(HAND))


def test_the_converter_reads_the_migrations_base_into_the_committed_records_keys():
    """What migrate-branch relies on (§8), held only where §4 makes it permanent (R3's E2): every decision the a5cf4bd
    fixtures convert to is in the tree, field for field and body for body, since a decision never changes; every
    lesson and backlog row keeps its path, since its id and slug never change; a gap may be deleted when its fix
    lands. Records added later are free."""
    committed = {r.path: r for r in records.load_records(rtree.tree_files(ROOT))[0]}
    for record in _migrated().records:
        if record.family == "gaps" and record.path not in committed:
            continue
        assert record.path in committed, record.path
        if record.family == "decisions":
            assert dict(record.meta) == dict(committed[record.path].meta), record.path
            assert record.body == committed[record.path].body, record.path


def test_the_migrated_tree_passes_every_record_check():
    result = _migrated()
    files = {r.path: records.record_text(r) for r in result.records} | result.headers
    names = ("CLAUDE.md", "docs/design/reviews/docs_contracts/rulings.md")
    repo = {p: (ROOT / p).read_text(encoding="utf-8") for p in names}
    recs, _ = records.load_records(files)
    generated = index.generate(recs, index.headers_of(files))[0]
    docs = {p.relative_to(ROOT).as_posix(): p for p in (ROOT / "docs").rglob("*.md")}
    repo |= {
        r: p.read_text(encoding="utf-8")
        for r, p in docs.items()
        if not r.startswith(rtree.ROOTS) and r not in generated
    }
    files |= generated | repo
    found = _check(files)
    # Only the status prose remains: the presentation commit took it out of those 22 rows by hand (R3's E1)
    assert all("its prose states the status" in p for p in found), found
    assert len(found) == 22
    assert lint_ids.check_decisions(files) == []


def test_the_budgets_are_each_familys_longest_record_rounded_up_to_the_next_hundred():
    result = _migrated()
    for family in records.FAMILIES:
        longest = max(records.words(r.body) for r in result.records if r.family == family.name)
        assert family.budget_words == (longest // 100 + 1) * 100, (family.name, longest)


def test_front_matter_dates_are_quoted_strings():
    result = _migrated()
    text = records.record_text(next(r for r in result.records if r.family == "lessons"))
    assert "date: '2026-11-16'" in text
    assert front(date="2026-11-16").count("'2026-11-16'") == 1


# -- the remaining refusals and the command lines ----------------------------------------------------------------------


def test_a_list_field_over_its_count_and_a_title_with_no_slug_are_refused():
    rel, text = decision("O1", "one", amends=[f"O{n}" for n in range(2, 70)])
    with pytest.raises(Refused, match="holds at most 64 items"):
        records.read_record(rel, text)
    with pytest.raises(Refused, match="no slug can be made"):
        records.slugify("§ — ¶")


def test_a_refused_record_is_a_finding_not_a_crash():
    rel, text = lesson(1, "one")
    files = tree(generated=False) | {rel: text.replace("'2026-11-20'", "2026-11-20")}
    found, problems = records.load_records(files)
    assert found == []
    assert problems[0].startswith("docs/lessons/1-one.md.date must be a quoted")


def test_without_lesson_records_the_base_lessons_come_from_its_lessons_file():
    base = {"docs/lessons_maxim_in_games.md": "### 3. Three (2026-11-01)\n", "docs/maxim_upstream/a.md": ""}
    branch = tree(lesson(3, "three"), ("docs/maxim_upstream/a.md", "As lesson 3 says.\n"))
    assert _check(branch, base) == []


def test_a_restatement_of_a_decision_id_names_it():
    files = tree(decision("O1", "one"), decision("o1-again", "o1-again", restates=["O1"]))
    assert _check(files) == []


def test_a_cycle_through_a_third_ruling_is_found_once_per_member():
    files = tree(
        decision("O1", "one", amends=["O2"]),
        decision("O2", "two", amends=["O3"]),
        decision("O3", "three", amends=["O1", "O2"]),
    )
    cycles = [p for p in _check(files) if "reaches itself" in p]
    assert cycles == [f"decision O{n} reaches itself through its relations" for n in (1, 2, 3)]


def test_lint_records_runs_alone_on_this_repository():
    assert lint.main(["--base", "HEAD"], ROOT) == 0
    assert lint.main(["--base", "no-such-ref"], ROOT) == 1


# -- round 1's folds: each refusal it named, now with a test that fails without it ------------------------------------


def test_a_duplicate_fix_must_leave_one_record():
    two = tree(decision("O1", "one"), decision("O1", "uno", log="beta"))
    assert sum("never deleted" in p for p in _check(tree(), two)) == 2


def test_amended_by_external_is_the_migrations_alone():
    rulings = ("docs/r/rulings.md", "| 41 | x |\n")
    base = tree(lesson(9, "nine"), rulings)
    added = decision("O2", "two", amended_by_external=[{"path": "docs/r/rulings.md", "ruling": "41"}])
    found = _check(tree(lesson(9, "nine"), added, rulings), base)
    assert any("only the migration writes amended_by_external" in p for p in found)


def test_an_upstream_citation_already_on_the_base_is_not_a_new_one():
    base = tree(lesson(9, "nine"), ("docs/maxim_upstream/a.md", "As lesson 12 shows.\n"))
    branch = tree(lesson(9, "nine"), ("docs/maxim_upstream/a.md", "As lesson 12 shows.\nMore.\n"))
    assert _check(branch, base) == []


@pytest.mark.parametrize("bad", ["a\x85b", "a\u2028b", "a|b"])
def test_a_title_holding_a_yaml_line_break_or_a_cell_separator_is_refused(bad):
    rel, text = lesson(7, "seven")
    raw = {**yaml.safe_load(records.split_record(rel, text)[0]), "title": bad}  # YAML itself folds \x85 on load
    with pytest.raises(Refused, match="one line"):
        records.LESSON.read(raw, rel)


def test_a_qualifier_is_one_of_todays_standings():
    rel, text = decision("D12", "d12", qualifier="superseded")
    with pytest.raises(Refused, match="must be one of"):
        records.read_record(rel, text)


MIGRATED_FROM = "a5cf4bd"  # the main the migration ran on (R3): the fixtures are its four files, byte for byte


def test_the_fixtures_are_the_files_the_migration_ran_on():
    """The round trip's fixtures are a frozen copy of main at the migration's base, every decision log included."""
    listed = git(ROOT, "ls-tree", "-r", "--name-only", MIGRATED_FROM, "--", *TODAY_FILES, "docs/design/decisions/")
    expected = {rel for rel in listed.stdout.split() if rel.endswith(".md")}
    copied = {p.relative_to(TODAY).as_posix() for p in TODAY.rglob("*.md")}
    assert copied == expected
    for rel in sorted(copied):
        assert (TODAY / rel).read_text(encoding="utf-8") == git(ROOT, "show", f"{MIGRATED_FROM}:{rel}").stdout, rel


# -- the remaining branches --------------------------------------------------------------------------------------------


def test_a_diamond_of_relations_is_no_cycle():
    files = tree(
        decision("O1", "one", amends=["O2", "O3"]),
        decision("O2", "two", amends=["O4"]),
        decision("O3", "three", amends=["O4"]),
        decision("O4", "four"),
    )
    assert _check(files) == []


def test_the_report_prints_each_finding_and_the_verdict(capsys):
    assert lint.report(["a finding"]) == 1
    assert lint.report([]) == 0
    out = capsys.readouterr()
    assert out.err == "a finding\n"
    assert out.out == "lint_records: FAIL (1 finding(s))\nlint_records: PASS (0 finding(s))\n"


def test_a_header_outside_a_family_directory_is_not_a_family_header():
    assert index.headers_of({"docs/other/_header.md": "x", "docs/lessons/_header.md": "y"}) == {"docs/lessons/": "y"}


# -- the owner's ruling on delta D1: a seal in the marker line ---------------------------------------------------------


def test_every_generated_file_is_sealed_and_any_edit_breaks_the_seal():
    files = _sample()
    for path in (
        "docs/lessons_maxim_in_games.md",
        "docs/design/decisions/alpha.md",
        "docs/generated/decisions_index.md",
    ):
        assert index.unedited(files[path]), path
    text = files["docs/standards_backlog.md"]
    assert not index.unedited(text.replace("The check.", "The check"))  # a removed character
    assert not index.unedited(text.replace("sha256:", "sha256:0"))  # a tampered seal
    assert not index.unedited(text.split("\n", 1)[1])  # no marker line at all
    assert not index.unedited("<!-- not generated -->\nx\n")


def test_a_hand_deletion_is_an_edit_for_the_lint_too():
    files = _sample()
    files["docs/standards_backlog.md"] = files["docs/standards_backlog.md"].replace(
        "| B1 | A rule | The check. | step 9 | open |\n", ""
    )
    (finding,) = _check(files)
    assert "it was edited since `index` wrote it" in finding


def test_during_a_merge_only_a_line_no_generation_produces_is_an_edit():
    files = _sample()
    path = "docs/standards_backlog.md"
    conflicted = files[path].replace("| B1 |", "<<<<<<< ours\n| B1 |", 1) + "=======\n>>>>>>> theirs\n"
    assert index.edit_found(path, conflicted, [files], merging=True) is None
    assert index.edit_found(path, conflicted.replace("The check.", "Mine."), [files], merging=True).startswith("holds")


def _red_gate_reasons() -> dict[str, str]:
    """Every strict red gate's reason in tests/, by test id."""
    out = {}
    for path in sorted((ROOT / "tests").glob("test_*.py")):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if not isinstance(node, ast.FunctionDef):
                continue
            for dec in node.decorator_list:
                if isinstance(dec, ast.Call) and getattr(dec.func, "attr", "") == "xfail":
                    reason = next((k.value for k in dec.keywords if k.arg == "reason"), None)
                    if isinstance(reason, ast.Constant) and isinstance(reason.value, str):
                        out[f"tests/{path.name}::{node.name}"] = reason.value
    return out


def test_every_gaps_red_gate_names_its_gap_and_every_named_gap_exists():
    """Records_layout §5 (A-S7): a red gate's reason names its gap's slug, so the gap and its gate can't drift apart."""
    recs, problems = records.load_records(rtree.tree_files(ROOT))
    assert problems == []
    gaps = {r.slug: r for r in recs if r.family == "gaps"}
    reasons = _red_gate_reasons()
    for slug, record in gaps.items():
        gate = str(record.meta["gate"])
        if gate.startswith("tests/"):
            assert gate in reasons, f"{slug}'s gate {gate} is no strict red gate"
            assert f"Known gap `{slug}`" in reasons[gate], gate
    for test, reason in reasons.items():
        for named in re.findall(r"Known gap `([^`]+)`", reason):
            assert named in gaps, f"{test} names gap {named}, which no record holds"
        if "known_gaps.md" in reason:
            assert re.search(r"Known gap `[^`]+`", reason), f"{test} cites the Known gaps but names no gap"


# -- §6's forms ---------------------------------------------------------------------------------------------------


def test_a_decision_log_is_in_id_order_with_the_qualifier_as_how_it_was_ruled():
    files = tree(decision("O10", "ten"), decision("O2", "two", qualifier="provisional"), decision("O9", "nine"))
    log = files["docs/design/decisions/alpha.md"]
    assert log.index("| O2 (ruled provisional) |") < log.index("| O9 |") < log.index("| O10 |")
    assert "| O2 (ruled provisional) | **A ruling.** Its text. | owner, 2026-11-20 | §1 | live |" in log  # RL18


def test_a_rulings_lines_and_a_bar_become_one_safe_table_cell():
    files = tree(decision("O1", "one", body="**A ruling.** First line\nsecond | third.\n"))
    assert "| **A ruling.** First line second \\| third. |" in files["docs/design/decisions/alpha.md"]


def test_the_backlog_table_renders_status_from_its_fields():
    files = tree(backlog_row(1, "a", status="done in part", done_in="PR #9"), backlog_row(2, "b", lands_with="unknown"))
    table = files["docs/standards_backlog.md"]
    assert "| B1 | A rule | The check. | step 9 | done in part (PR #9) |" in table
    assert "| B2 | A rule | The check. | — | open |" in table


def test_gaps_are_grouped_by_kind_with_slug_gate_and_step_shown():
    files = tree(gap("b-gap", kind="performance"), gap("a-gap", gate="tests/test_x.py::test_y"), gap("c-gap"))
    text = files["docs/known_gaps.md"]
    assert (
        text.index("## Physics") < text.index("### `a-gap`") < text.index("### `c-gap`") < text.index("## Performance")
    )
    assert text.index("## Performance") < text.index("### `b-gap`")
    assert "*Red gate:* `tests/test_x.py::test_y`. *Closes at:* step 8." in text
    assert "*Red gate:* none: untested. *Closes at:* step 8." in text


def test_the_lessons_file_opens_with_its_index_and_shows_each_amended_trail():
    trail = ({"date": "2026-11-21", "why": "reworded"},)
    files = tree(lesson(2, "two", section="Time", amended=trail), lesson(1, "one"))
    text = files["docs/lessons_maxim_in_games.md"]
    assert text.index("## Index") < text.index("| 1 | one | One |") < text.index("| 2 | two | Two |")
    assert text.index("| 2 | two | Two |") < text.index("## World and physics") < text.index("## Time")
    assert "### 2. Two (2026-11-20)\n\nText.\n\n- *Amended 2026-11-21:* reworded\n" in text


# -- R3's round-1 folds ----------------------------------------------------------------------------------------------


def test_an_owner_section_under_a_foreign_log_or_naming_no_file_is_refused():
    """R3's A2: the entry would never render, or would cite nothing, and a decision never changes once merged."""
    bad = [{"log": "nosuchlog", "path": "docs/no/such.md", "cell": "§1"}]
    found = _check(tree(decision("O1", "one", owner_section=bad)))
    assert any("owner_section names log nosuchlog, which doesn't list this decision" in p for p in found)
    assert any("owner_section's path docs/no/such.md is no file in the tree" in p for p in found)


@pytest.mark.parametrize(
    ("lands_with", "body"),
    [("open", "The check.\n"), ("**done** (PR #1)", "The check.\n"), ("step 9", "**done in part** (x): more.\n")],
)
def test_prose_that_states_a_backlog_status_is_refused(lands_with, body):
    """R3's E1: from the presentation commit, the status field is its one owner (§4)."""
    found = _check(tree(backlog_row(1, "a", lands_with=lands_with, body=body)))
    assert any("its prose states the status" in p for p in found)


def test_a_record_that_newly_becomes_unknown_is_refused():
    """R3's E5: only the migration writes unknown."""
    base = tree(lesson(9, "nine"), backlog_row(1, "a"))
    found = _check(tree(lesson(9, "nine"), backlog_row(1, "a", status="unknown")), base)
    assert any("status became unknown; only the migration writes unknown" in p for p in found)


def test_each_log_shows_its_own_wording_and_a_re_ruling_reads_as_one():
    """R3's A3, W1 and W9."""
    wording = [{"log": "beta", "ruling": "Beta's wording, with more."}]
    files = tree(decision("O3", "x", also_in=["beta"], wordings=wording, qualifier="re-ruled"))
    assert "| O3 (re-ruled) | **A ruling.** Its text. |" in files["docs/design/decisions/alpha.md"]
    assert "| O3 (re-ruled) | Beta's wording, with more. |" in files["docs/design/decisions/beta.md"]


def test_done_in_shows_only_when_the_row_is_not_open():
    """R3's W2: §4 gives done_in "when not open"."""
    files = tree(backlog_row(1, "a", status="open", done_in="PR #9"))
    assert "| B1 | A rule | The check. | step 9 | open |" in files["docs/standards_backlog.md"]


def test_a_gaps_named_red_gate_is_the_one_its_record_names():
    """R3's W11: the reason names gap X, so X's gate must be that test."""
    reasons = _red_gate_reasons()
    gaps = {r.slug: r for r in records.load_records(rtree.tree_files(ROOT))[0] if r.family == "gaps"}
    for test, reason in reasons.items():
        for named in re.findall(r"Known gap `([^`]+)`", reason):
            assert gaps[named].meta["gate"] == test, (test, named)


def test_a_wording_under_the_records_own_log_or_twice_is_refused():
    """Delta DA2: a wording under the record's own log hides its body; one under a log it isn't in never renders."""
    own = [{"log": "alpha", "ruling": "Hides the body."}]
    found = _check(tree(decision("O3", "x", also_in=["beta"], wordings=own)))
    assert any("wordings names log alpha, which isn't one of its other logs" in p for p in found)
    twice = [{"log": "beta", "ruling": "One."}, {"log": "beta", "ruling": "Two."}]
    assert any("named twice" in p for p in _check(tree(decision("O3", "x", also_in=["beta"], wordings=twice))))
