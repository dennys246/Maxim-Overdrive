"""Records under concurrent branches (``docs/design/records_layout.md`` §5, §6; §9 R1).

Git repositories are made in ``tmp_path``, with an ``origin`` that is a local bare repository, and every git call runs
with ``tests/_gitutil.py``'s isolated environment, so nothing reaches a repository named in the session's.
"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path

import pytest

from tests._gitutil import git, isolated_env
from tests._records import (
    HEADERS,
    backlog_row,
    cli,
    decision,
    gap,
    lesson,
    lint_ids,
    records,
    renumber,
    rgit,
    rtree,
    tree,
)
from tests._records import _load as _load_script

# -- repositories ---------------------------------------------------------------------------------------------------


def _write(root: Path, files: Mapping[str, str | None]) -> None:
    for rel, text in files.items():
        path = root / rel
        if text is None:
            path.unlink()
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)


def _commit(root: Path, files: Mapping[str, str | None], message: str) -> None:
    _write(root, files)
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", message)


def _repo(tmp_path: Path, files: dict[str, str]) -> tuple[Path, Path]:
    """(origin, a clone on main) with ``files`` as main's first commit."""
    origin = tmp_path / "origin.git"
    git(tmp_path, "init", "-q", "--bare", "-b", "main", str(origin))
    work = tmp_path / "work"
    git(tmp_path, "init", "-q", "-b", "main", str(work))
    git(work, "remote", "add", "origin", str(origin))
    _commit(work, files, "base")
    git(work, "push", "-q", "origin", "main")
    return origin, work


def _clone(tmp_path: Path, origin: Path, name: str) -> Path:
    other = tmp_path / name
    git(tmp_path, "clone", "-q", str(origin), str(other))
    return other


def _git(root: Path):
    return rgit.Git(root, isolated_env())


def _regenerate(root: Path) -> None:
    assert cli.index(root, _git(root)) == 0


GENERATED = ("docs/lessons_maxim_in_games.md", "docs/known_gaps.md", "docs/standards_backlog.md")


def _files(root: Path) -> dict[str, str]:
    out = rtree.tree_files(
        root, (*rtree.ROOTS, *GENERATED, "docs/generated/", "docs/notes.md", "docs/design/decisions/")
    )
    return {k: v for k, v in out.items()}


# -- the generated index is the detector (§5, RL9) -----------------------------------------------------------------


@pytest.mark.parametrize(
    ("mine", "theirs", "duplicate"),
    [(("O2", "a"), ("O3", "b"), False), (("O2", "a"), ("O2", "b"), True)],
)
def test_two_branches_adding_to_one_family_conflict_in_its_index(tmp_path, mine, theirs, duplicate):
    _, work = _repo(tmp_path, tree(decision("O1", "one")))
    git(work, "checkout", "-q", "-b", "theirs")
    _commit(work, dict([decision(*theirs)]), "theirs")
    _regenerate(work)
    _commit(work, {}, "theirs: index")
    git(work, "checkout", "-q", "main")
    git(work, "checkout", "-q", "-b", "mine")
    _commit(work, dict([decision(*mine)]), "mine")
    _regenerate(work)
    _commit(work, {}, "mine: index")
    merged = git(work, "merge", "-q", "theirs", check=False)
    assert merged.returncode != 0
    assert "docs/generated/decisions_index.md" in git(work, "diff", "--name-only", "--diff-filter=U").stdout
    _regenerate(work)  # the conflict is resolved by the command, never by hand
    found = lint_ids.check_ids(_files(work))
    assert any(f"decisions id {mine[0]} is held by 2 records" in p for p in found) == duplicate


@pytest.mark.parametrize(("mine", "theirs", "duplicate"), [((3, "c"), (4, "d"), False), ((3, "c"), (3, "d"), True)])
def test_two_branches_adding_lessons_conflict_in_the_lessons_index(tmp_path, mine, theirs, duplicate):
    """C SF-3 (RL9): the lessons file's id-ordered index is the lessons' detector. Two lessons with two numbers
    conflict there too, though their full texts may land in different sections."""
    _, work = _repo(tmp_path, tree(lesson(1, "one"), lesson(2, "two", section="Time")))
    git(work, "checkout", "-q", "-b", "theirs")
    _commit(work, dict([lesson(*theirs, section="Time")]), "theirs")
    _regenerate(work)
    _commit(work, {}, "theirs: index")
    git(work, "checkout", "-q", "main")
    git(work, "checkout", "-q", "-b", "mine")
    _commit(work, dict([lesson(*mine)]), "mine")
    _regenerate(work)
    _commit(work, {}, "mine: index")
    assert git(work, "merge", "-q", "theirs", check=False).returncode != 0
    assert "docs/lessons_maxim_in_games.md" in git(work, "diff", "--name-only", "--diff-filter=U").stdout
    _regenerate(work)
    found = lint_ids.check_ids(_files(work))
    assert any(f"lessons id {mine[0]} is held by 2 records" in p for p in found) == duplicate


def test_one_id_with_one_slug_on_two_branches_is_an_add_add_conflict(tmp_path):
    _, work = _repo(tmp_path, tree(decision("O1", "one")))
    rel, text = decision("O2", "same")
    git(work, "checkout", "-q", "-b", "theirs")
    _commit(work, {rel: text.replace("Its text.", "Theirs.")}, "theirs")
    git(work, "checkout", "-q", "main")
    git(work, "checkout", "-q", "-b", "mine")
    _commit(work, {rel: text}, "mine")
    assert git(work, "merge", "-q", "theirs", check=False).returncode != 0
    assert rel in git(work, "diff", "--name-only", "--diff-filter=U").stdout


def test_index_refuses_a_generated_file_holding_an_entry_no_record_holds(tmp_path, capsys):
    _, work = _repo(tmp_path, tree(decision("O1", "one")))
    log = work / "docs/design/decisions/alpha.md"
    log.write_text(log.read_text() + "| O9 | **Hand-made.** | owner, 2026-11-20 | — | live |\n")
    before = log.read_text()
    assert cli.index(work, _git(work)) == 1
    assert (
        "holds '| O9 | **Hand-made.** | owner, 2026-11-20 | — | live |', which no record generates"
        in capsys.readouterr().err
    )
    assert log.read_text() == before  # nothing was written


def test_index_refuses_an_edit_inside_an_existing_entry(tmp_path, capsys):
    _, work = _repo(tmp_path, tree(lesson(1, "one", body="The first.\n")))
    path = work / "docs/lessons_maxim_in_games.md"
    _commit(
        work, {"docs/lessons_maxim_in_games.md": path.read_text().replace("The first.", "The first, amended.")}, "edit"
    )
    assert cli.index(work, _git(work)) == 1
    assert "holds 'The first, amended.', which no record generates" in capsys.readouterr().err
    assert "The first, amended." in path.read_text()  # nothing was discarded


def test_index_regenerates_after_a_committed_record_change(tmp_path):
    _, work = _repo(tmp_path, tree(gap("a-gap"), gap("b-gap"), lesson(1, "one")))
    git(work, "fetch", "-q", "origin")
    rel, text = lesson(1, "one", title="Uno")
    _commit(work, {"docs/known_gaps/a-gap.md": None, rel: text}, "delete a gap, retitle a lesson; no index")
    _regenerate(work)
    assert "### 1. Uno" in (work / "docs/lessons_maxim_in_games.md").read_text()


def test_index_regenerates_after_a_gap_is_deleted(tmp_path):
    _, work = _repo(tmp_path, tree(gap("a-gap"), gap("b-gap")))
    (work / "docs/known_gaps/a-gap.md").unlink()
    _regenerate(work)
    assert "A gap" in (work / "docs/known_gaps.md").read_text()
    assert (work / "docs/known_gaps.md").read_text().count("\n### `") == 1


# -- renumber's choices, on a planned tree (§5) ----------------------------------------------------------------------


def _own(*hunks: tuple[str, tuple[str, ...], tuple[int, ...]]) -> dict[str, list[object]]:
    out: dict[str, list[object]] = {}
    for rel, removed, added in hunks:
        out.setdefault(rel, []).append(rgit.Hunk(removed, added))
    return out


def _plan(files: dict[str, str], base: set[str], hunks: dict[str, list[object]], *pairs: str):
    return renumber.plan(files, base, hunks, renumber.parse_mapping(list(pairs)))


def test_renumber_rewrites_the_branchs_own_citation_and_lists_mains():
    mine_rel, mine = decision("O5", "mine")
    files = {mine_rel: mine, "docs/notes.md": "Main cites O5.\nThe branch cites O5.\n"}
    hunks = _own((mine_rel, (), tuple(range(1, 12))), ("docs/notes.md", (), (2,)))
    writes, report = _plan(files, set(), hunks, "O5=O6")
    assert writes["docs/notes.md"] == "Main cites O5.\nThe branch cites O6.\n"
    assert report.listed == ["docs/notes.md:1: Main cites O5."]
    assert writes[mine_rel] is None
    assert (
        records.read_record(
            "docs/design/decisions/alpha/O6-mine.md", writes["docs/design/decisions/alpha/O6-mine.md"]
        ).id
        == "O6"
    )


def test_a_hand_resolved_line_holding_both_citations_is_listed_not_rewritten():
    files = {"docs/notes.md": "Shared, O5 main and O5 branch.\n"}
    hunks = _own(("docs/notes.md", ("Shared, O5 main.",), (1,)))
    writes, report = _plan(files, set(), hunks, "O5=O6")
    assert writes == {}
    assert "docs/notes.md:1: Shared, O5 main and O5 branch." in report.listed


def test_renumber_never_rewrites_a_frozen_file_an_upstream_draft_or_a_review_finding():
    files = {
        "docs/frozen/a.md": "Cites O5.\n",
        "docs/frozen/freeze.sha256": "0" * 64 + "  a.md\n",
        "docs/maxim_upstream/x.md": "Cites O5 and lesson 44.\n",
        "docs/design/reviews/r/x.md": "Finding O5: a defect.\n",
    }
    hunks = _own(*((rel, (), (1,)) for rel in files))
    writes, report = _plan(files, set(), hunks, "O5=O6", "44=45")
    assert writes == {}
    assert report.rewritten == []


def test_renumber_still_renames_the_branchs_record_when_mains_of_that_number_is_cited_upstream():
    mine_rel, mine = lesson(44, "mine")
    main_rel, main = lesson(44, "theirs")
    files = {
        mine_rel: mine,
        main_rel: main,
        "docs/maxim_upstream/x.md": "As lesson 44 shows.\n",
        "docs/a.md": "See lesson 44.\n",
    }
    hunks = _own((mine_rel, (), tuple(range(1, 12))), ("docs/a.md", (), (1,)))
    writes, _report = _plan(files, {main_rel}, hunks, "44=45")
    assert writes[mine_rel] is None
    assert "docs/lessons/45-mine.md" in writes
    assert writes["docs/a.md"] == "See lesson 45.\n"
    assert "docs/maxim_upstream/x.md" not in writes
    assert main_rel not in writes


def test_a_range_mapping_applies_at_once():
    files = {"docs/a.md": "O5 then O6.\n"}
    writes, _ = _plan(files, set(), _own(("docs/a.md", (), (1,))), "O5=O6", "O6=O7")
    assert writes["docs/a.md"] == "O6 then O7.\n"


def test_a_decision_id_is_rewritten_only_as_a_whole_token():
    files = {"docs/a.md": "O5, PH2-O5, O55, O5a and `O5`.\n"}
    writes, _ = _plan(files, set(), _own(("docs/a.md", (), (1,))), "O5=O6")
    assert writes["docs/a.md"] == "O6, PH2-O5, O55, O5a and `O6`.\n"


@pytest.mark.parametrize("pairs", [["O5"], ["O5=O5"], ["O5=6"], ["O5=O6", "O5=O7"], ["a-slug=b-slug"]])
def test_a_mapping_that_cant_be_done_is_refused(pairs):
    with pytest.raises(renumber.RenumberError):
        renumber.parse_mapping(pairs)


def test_a_relation_to_a_renumbered_id_moves_with_it():
    a_rel, a = decision("O5", "mine")
    b_rel, b = decision("O7", "later", amends=["O5"])
    hunks = _own((a_rel, (), tuple(range(1, 12))), (b_rel, (), tuple(range(1, 14))))
    writes, _ = _plan({a_rel: a, b_rel: b}, set(), hunks, "O5=O6")
    assert records.read_record(b_rel, writes[b_rel]).strings("amends") == ("O6",)


# -- renumber in a repository: the base is a freshly fetched origin/main (RL12) -------------------------------------


def _collision(tmp_path: Path) -> tuple[Path, Path]:
    """Main and a branch that both took O5; the branch has merged main, and local main is stale."""
    origin, work = _repo(tmp_path, tree(decision("O1", "one"), ("docs/notes.md", "Intro.\n")))
    git(work, "checkout", "-q", "-b", "phase1/mine")
    _commit(work, dict([decision("O5", "mine")]) | {"docs/notes.md": "Intro.\nThe branch cites O5.\n"}, "mine")
    other = _clone(tmp_path, origin, "other")
    _commit(other, dict([decision("O5", "theirs")]) | {"docs/notes.md": "Main cites O5.\nIntro.\n"}, "theirs")
    _regenerate(other)
    _commit(other, {}, "theirs: index")
    git(other, "push", "-q", "origin", "main")
    git(work, "fetch", "-q", "origin")
    merged = git(work, "merge", "-q", "--no-edit", "origin/main", check=False)
    if merged.returncode != 0:  # the generated files conflict, as they should: the command resolves them
        _regenerate(work)
        git(work, "add", "-A")
        git(work, "commit", "-q", "--no-edit")
    return origin, work


def test_renumber_in_a_repository_with_a_stale_local_main(tmp_path, capsys):
    _, work = _collision(tmp_path)
    assert git(work, "rev-parse", "main").stdout != git(work, "rev-parse", "origin/main").stdout  # local main is stale
    assert cli.renumber(work, _git(work), ["O5=O6"], None) == 0
    assert (work / "docs/notes.md").read_text() == "Main cites O5.\nIntro.\nThe branch cites O6.\n"
    assert (work / "docs/design/decisions/alpha/O6-mine.md").is_file()
    assert (work / "docs/design/decisions/alpha/O5-theirs.md").is_file()
    assert "docs/notes.md:1: Main cites O5." in capsys.readouterr().out
    assert lint_ids.check_ids(_files(work)) == []


def test_renumber_refuses_during_an_uncommitted_merge(tmp_path, capsys):
    origin, work = _repo(tmp_path, tree(decision("O1", "one")))
    git(work, "checkout", "-q", "-b", "phase1/mine")
    _commit(work, {"docs/a.md": "Mine.\n"}, "mine")
    other = _clone(tmp_path, origin, "other")
    _commit(other, {"docs/b.md": "Theirs.\n"}, "theirs")
    git(other, "push", "-q", "origin", "main")
    git(work, "fetch", "-q", "origin")
    git(work, "merge", "-q", "--no-commit", "--no-ff", "origin/main")
    assert cli.renumber(work, _git(work), ["O1=O2"], None) == 1
    assert "refused during an uncommitted merge" in capsys.readouterr().err


def test_renumber_merged_renames_that_prs_record_and_rewrites_its_merges_lines(tmp_path):
    _origin, work = _repo(tmp_path, tree(decision("O1", "one"), ("docs/notes.md", "Intro.\n")))
    for n, (slug, note) in enumerate((("first", "docs/a.md"), ("second", "docs/b.md")), start=1):
        git(work, "checkout", "-q", "-b", f"phase1/{slug}", "main")
        _commit(work, dict([decision("O5", slug)]) | {note: f"The {slug} cites O5.\n"}, slug)
        git(work, "checkout", "-q", "main")
        git(work, "merge", "-q", "--no-ff", "-m", f"Merge pull request #{n} from x/{slug}", f"phase1/{slug}")
    _regenerate(work)
    _commit(work, {}, "index")
    git(work, "push", "-q", "origin", "main")
    git(work, "checkout", "-q", "-b", "phase1/fix-duplicate")
    assert cli.renumber(work, _git(work), ["O5=O6"], "2") == 0
    assert (work / "docs/design/decisions/alpha/O6-second.md").is_file()
    assert (work / "docs/design/decisions/alpha/O5-first.md").is_file()
    assert (work / "docs/b.md").read_text() == "The second cites O6.\n"
    assert (work / "docs/a.md").read_text() == "The first cites O5.\n"
    assert lint_ids.check_ids(_files(work)) == []


def test_the_headers_fixture_matches_the_families():
    roots = {f.root for f in records.FAMILIES}
    assert {k.rsplit("/", 2)[0] + "/" if "decisions/" in k else k.rsplit("/", 1)[0] + "/" for k in HEADERS} == roots


# -- the command line, and the remaining refusals -------------------------------------------------------------------


def test_the_command_line_dispatches_each_command(tmp_path, capsys):
    _, work = _repo(tmp_path, tree(decision("O1", "one")))
    env = isolated_env()
    assert cli.main(["index"], cwd=work / "docs", env=env) == 0  # from a subdirectory, it still reads the whole tree
    assert "records index: 6 generated file(s), 1 record(s)" in capsys.readouterr().out
    assert cli.main(["renumber", "O1"], cwd=work, env=env) == 1
    assert "is not old=new" in capsys.readouterr().err


def test_index_refuses_records_whose_family_has_no_header(tmp_path, capsys):
    files = tree(decision("O1", "one"))
    del files["docs/design/decisions/alpha/_header.md"]
    _, work = _repo(tmp_path, files)
    assert cli.index(work, _git(work)) == 1
    assert "is a decision's log but has no _header.md" in capsys.readouterr().err


def test_hunks_name_removed_lines_and_count_an_untracked_file_as_all_added(tmp_path):
    _, work = _repo(tmp_path, {"docs/a.md": "one\n-- two\nthree\n"})
    (work / "docs/a.md").write_text("one\nTWO\nthree\nfour\n")
    (work / "docs/new.md").write_text("x\ny\n")
    hunks = _git(work).hunks("HEAD")
    assert hunks["docs/a.md"] == [rgit.Hunk(("-- two",), (2,)), rgit.Hunk((), (4,))]
    assert hunks["docs/new.md"] == [rgit.Hunk((), (1, 2, 3))]


# -- round 1's folds ---------------------------------------------------------------------------------------------------


def test_two_branches_adding_backlog_rows_conflict_in_its_table_and_the_duplicate_is_caught(tmp_path):
    guards = _load_script("lint_guards")
    _, work = _repo(tmp_path, tree(backlog_row(1, "one")))
    git(work, "checkout", "-q", "-b", "theirs")
    _commit(work, dict([backlog_row(2, "theirs", body="Their check.\n")]), "theirs")
    _regenerate(work)
    _commit(work, {}, "theirs: index")
    git(work, "checkout", "-q", "main")
    git(work, "checkout", "-q", "-b", "mine")
    _commit(work, dict([backlog_row(2, "mine", body="My check.\n")]), "mine")
    _regenerate(work)
    _commit(work, {}, "mine: index")
    assert git(work, "merge", "-q", "theirs", check=False).returncode != 0
    assert "docs/standards_backlog.md" in git(work, "diff", "--name-only", "--diff-filter=U").stdout
    _regenerate(work)
    ids = guards.backlog_numbers(rtree.tree_files(work))
    assert sorted(ids) == [1, 2, 2]


def test_index_allows_a_line_heads_records_generate_and_nothing_else_does(tmp_path):
    """The HEAD allowance, with bodies that differ, so the deleted gap's line is generated by HEAD alone."""
    _, work = _repo(tmp_path, tree(gap("a-gap", body="**A gap.** One; step 8 closes it.\n"), gap("b-gap")))
    (work / "docs/known_gaps/a-gap.md").unlink()
    _regenerate(work)
    assert "One; step 8" not in (work / "docs/known_gaps.md").read_text()


def test_hunks_read_names_with_spaces_and_non_ascii_whatever_the_config(tmp_path):
    _, work = _repo(tmp_path, {"docs/caf\u00e9 notes.md": "one\n"})
    git(work, "config", "diff.noprefix", "true")
    (work / "docs/caf\u00e9 notes.md").write_text("one\ntwo\n")
    (work / "docs/a.png").write_bytes(b"\x89PNG\xff\xfe")
    assert _git(work).hunks("HEAD") == {"docs/caf\u00e9 notes.md": [rgit.Hunk((), (2,))]}


def test_renumber_rewrites_an_untracked_files_citation(tmp_path):
    _, work = _repo(tmp_path, tree(decision("O1", "one")))
    git(work, "checkout", "-q", "-b", "phase1/mine")
    _write(work, dict([decision("O5", "mine")]) | {"docs/plans/x.md": "Cites O5.\n"})
    assert cli.renumber(work, _git(work), ["O5=O6"], None) == 0
    assert (work / "docs/plans/x.md").read_text() == "Cites O6.\n"


def test_renumber_refuses_two_ids_to_one_and_a_rename_onto_a_record():
    with pytest.raises(renumber.RenumberError, match="two ids are mapped to O7"):
        renumber.parse_mapping(["O5=O7", "O6=O7"])
    mine_rel, mine = decision("O5", "x")
    main_rel, main = decision("O6", "x", body="**Keep me.**\n")
    with pytest.raises(renumber.RenumberError, match="is another record already"):
        _plan({mine_rel: mine, main_rel: main}, {main_rel}, _own((mine_rel, (), tuple(range(1, 12)))), "O5=O6")


def test_renumber_refuses_cleanly_when_git_fails(tmp_path, capsys):
    _, work = _repo(tmp_path, tree(decision("O1", "one")))
    git(work, "remote", "set-url", "origin", str(tmp_path / "nowhere.git"))
    assert cli.renumber(work, _git(work), ["O1=O2"], None) == 1
    assert "records renumber: git fetch -q failed" in capsys.readouterr().err


def test_renumber_merged_lists_a_hand_resolved_line_holding_both_citations(tmp_path):
    _origin, work = _repo(tmp_path, tree(decision("O1", "one"), ("docs/notes.md", "Shared.\n")))
    git(work, "checkout", "-q", "-b", "phase1/first")
    _commit(work, dict([decision("O5", "first")]) | {"docs/notes.md": "Shared, O5 first.\n"}, "first")
    git(work, "checkout", "-q", "main")
    git(work, "merge", "-q", "--no-ff", "-m", "Merge pull request #1 from x/first", "phase1/first")
    git(work, "checkout", "-q", "-b", "phase1/second", "main~1")
    _commit(work, dict([decision("O5", "second")]) | {"docs/notes.md": "Shared, O5 second.\n"}, "second")
    git(work, "merge", "-q", "main", check=False)  # the second PR's session resolves the line by hand
    _write(work, {"docs/notes.md": "Shared, O5 first and O5 second.\n"})
    _regenerate(work)
    git(work, "add", "-A")
    git(work, "commit", "-q", "--no-edit")
    git(work, "checkout", "-q", "main")
    git(work, "merge", "-q", "--no-ff", "-m", "Merge pull request #2 from x/second", "phase1/second")
    git(work, "push", "-q", "origin", "main")
    git(work, "checkout", "-q", "-b", "phase1/fix-duplicate")
    named = git(work, "log", "--merges", "--first-parent", "--format=%s", "-1", "--diff-filter=A", "--",
                "docs/design/decisions/alpha/O5-second.md").stdout  # fmt: skip
    assert named.startswith("Merge pull request #2 ")  # the command lint_ids' message gives names the PR
    assert cli.renumber(work, _git(work), ["O5=O6"], "2") == 0
    assert (work / "docs/notes.md").read_text() == "Shared, O5 first and O5 second.\n"  # listed, not rewritten
    assert (work / "docs/design/decisions/alpha/O6-second.md").is_file()


def test_renumber_renames_only_the_family_an_id_belongs_to():
    d_rel, d = decision("B5", "a-decision-shaped-like-a-row")
    b_rel, b = backlog_row(5, "a-row")
    hunks = _own((d_rel, (), tuple(range(1, 12))), (b_rel, (), tuple(range(1, 12))))
    writes, report = _plan({d_rel: d, b_rel: b}, set(), hunks, "B5=B6")
    assert report.renamed == [(b_rel, "docs/standards_backlog/B6-a-row.md")]
    assert d_rel not in writes or writes[d_rel] is not None


# -- the remaining branches --------------------------------------------------------------------------------------------


def test_index_in_a_repository_with_no_origin_main(tmp_path):
    _, work = _repo(tmp_path, tree(decision("O1", "one")))
    git(work, "remote", "remove", "origin")
    _regenerate(work)


def test_renumber_reads_past_a_deleted_file_and_a_binary_one(tmp_path):
    _, work = _repo(tmp_path, tree(decision("O1", "one"), ("docs/gone.md", "x\n")))
    git(work, "checkout", "-q", "-b", "phase1/mine")
    (work / "docs/gone.md").unlink()
    (work / "docs/a.png").write_bytes(b"\x89PNG\xff\xfe")
    _write(work, dict([decision("O5", "mine")]))
    assert cli.renumber(work, _git(work), ["O5=O6"], None) == 0
    assert (work / "docs/design/decisions/alpha/O6-mine.md").is_file()


def test_renumber_merged_refuses_a_pr_with_no_merge_commit(tmp_path, capsys):
    _, work = _repo(tmp_path, tree(decision("O1", "one")))
    git(work, "fetch", "-q", "origin")
    assert cli.renumber(work, _git(work), ["O1=O2"], "9") == 1
    assert "origin/main has 0 merge commits for PR #9" in capsys.readouterr().err


def test_files_at_reads_markdown_blobs_only(tmp_path):
    _, work = _repo(tmp_path, {"docs/a.md": "a\n", "docs/b.png": "png\n"})
    assert _git(work).files_at("HEAD", ("docs/",)) == {"docs/a.md": "a\n"}


# -- the owner's ruling on delta D1: a seal in the marker line ---------------------------------------------------------


def test_the_authoring_loop_regenerates_an_uncommitted_record_twice(tmp_path):
    """Delta D1, scenario 1: write a record, index, revise it, index again."""
    _, work = _repo(tmp_path, tree(lesson(1, "one")))
    _write(work, dict([lesson(50, "fifty", body="Draft text.\n")]))
    _regenerate(work)
    _write(work, dict([lesson(50, "fifty", body="Better text.\n")]))
    _regenerate(work)
    text = (work / "docs/lessons_maxim_in_games.md").read_text()
    assert "Better text." in text
    assert "Draft text." not in text


def test_renumber_on_an_uncommitted_indexed_record_regenerates(tmp_path):
    """Delta D1, scenario 2."""
    _, work = _repo(tmp_path, tree(decision("O1", "one")))
    git(work, "checkout", "-q", "-b", "phase1/mine")
    _write(work, dict([decision("O5", "mine")]))
    _regenerate(work)
    assert cli.renumber(work, _git(work), ["O5=O6"], None) == 0
    log = (work / "docs/design/decisions/alpha.md").read_text()
    assert "| O6 |" in log
    assert "| O5 |" not in log


def test_a_committed_record_change_without_index_regenerates(tmp_path):
    """Delta D1, scenario 3: the generated file is stale, not edited."""
    _, work = _repo(tmp_path, tree(lesson(1, "one")))
    git(work, "checkout", "-q", "-b", "phase1/mine")
    _write(work, dict([lesson(50, "fifty")]))
    _regenerate(work)
    _commit(work, {}, "lesson 50")
    _commit(work, dict([lesson(50, "fifty", title="Retitled")]), "retitle, no index")
    _regenerate(work)
    assert "### 50. Retitled" in (work / "docs/lessons_maxim_in_games.md").read_text()


@pytest.mark.parametrize("edit", ["delete", "move"])
def test_index_refuses_a_line_removed_or_moved_by_hand(tmp_path, capsys, edit):
    """Delta D2: an edit that only removes or moves text breaks the seal, so it is refused, not reverted."""
    _, work = _repo(tmp_path, tree(lesson(1, "one", body="First.\n\nSecond.\n"), lesson(2, "two")))
    path = work / "docs/lessons_maxim_in_games.md"
    text = path.read_text()
    edited = text.replace("First.\n\nSecond.", "First.")
    if edit == "move":
        edited = edited.replace("\nText.\n", "\nText.\n\nSecond.\n")
    _commit(work, {"docs/lessons_maxim_in_games.md": edited}, f"{edit} a paragraph by hand")
    assert cli.index(work, _git(work)) == 1
    assert "was edited since `index` wrote it" in capsys.readouterr().err
    assert path.read_text() == edited  # nothing was discarded


@pytest.mark.parametrize(
    ("style", "keep"),
    [("merge", "theirs"), ("merge", "ours"), ("diff3", "theirs")],
)
def test_index_resolves_a_conflict_whichever_side_the_record_keeps(tmp_path, style, keep):
    """During a merge a conflict's sides come from each side's records: HEAD's (ours), MERGE_HEAD's (theirs) and,
    under diff3, the base's. Whichever the session keeps in the record, index regenerates from it (delta N4)."""
    _, work = _repo(tmp_path, tree(gap("a-gap", body="**A gap.** Base; step 8 closes it.\n"), gap("b-gap")))
    git(work, "config", "merge.conflictStyle", style)
    for side in ("theirs", "ours"):
        git(work, "checkout", "-q", "-b", side, "main")
        _commit(work, dict([gap("a-gap", body=f"**A gap.** {side.capitalize()}; step 8 closes it.\n")]), side)
        _regenerate(work)
        _commit(work, {}, f"{side}: index")
    assert git(work, "merge", "-q", "theirs", check=False).returncode != 0
    git(work, "checkout", f"--{keep}", "--", "docs/known_gaps/a-gap.md")
    _regenerate(work)
    assert f"{keep.capitalize()}; step 8" in (work / "docs/known_gaps.md").read_text()


def test_a_command_outside_a_repository_is_a_refusal_not_a_traceback(tmp_path, capsys):
    """Delta N2."""
    outside = tmp_path / "plain"
    outside.mkdir()
    assert cli.main(["index"], cwd=outside, env=isolated_env(GIT_CEILING_DIRECTORIES=str(tmp_path))) == 1
    assert "records: git rev-parse --show-toplevel failed: fatal: not a git repository" in capsys.readouterr().err


def test_hunks_key_a_c_quoted_name_by_its_real_name(tmp_path):
    """Delta N1: a quote or a backslash in a name is C-quoted even with core.quotePath=false."""
    name = 'docs/a"q\\b.md'
    _, work = _repo(tmp_path, {name: "one\n"})
    (work / name).write_text("one\ntwo\n")
    assert _git(work).hunks("HEAD") == {name: [rgit.Hunk((), (2,))]}
    assert rgit.unquote('"b/a\\"q\\\\b.md"') == 'b/a"q\\b.md'
    assert rgit.unquote("plain.md") == "plain.md"


def test_files_at_reads_every_blob_in_one_batch_byte_for_byte(tmp_path):
    """Delta D5: one cat-file --batch for every file; sizes are bytes, so non-ASCII text and a file without a final
    newline read back whole."""
    files = {"docs/café.md": "été\n", "docs/b.md": "no newline", "docs/c.md": "", "docs/d.txt": "x"}
    _, work = _repo(tmp_path, files)
    assert _git(work).files_at("HEAD") == {k: v for k, v in files.items() if k.endswith(".md")}
