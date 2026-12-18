"""Who holds each record id (``scripts/records_claims.py``): main and its history, every branch and detached worktree
main doesn't contain, and every worktree's staged and uncommitted records, read without writing.

Repositories are made in ``tmp_path``, with an ``origin`` that is a local bare repository, and git runs only through
``tests/_gitutil.py``'s isolated environment.
"""

from __future__ import annotations

import contextlib
import io
import os
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import pytest

from tests._gitutil import git, isolated_env
from tests._records import backlog_row, claims, cli, decision, gap, lesson, records, rgit

ROADMAP = "docs/roadmap.md"
FIRST = ("OD-C1", "The first item")


def _roadmap(*rows: tuple[str, str]) -> str:
    body = "".join(f"| {ident} | {title} | open |\n" for ident, title in rows)
    return f"# Roadmap\n\n| Item | What | Status |\n|---|---|---|\n{body}"


def _write(root: Path, files: Mapping[str, str]) -> None:
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text)


def _commit(root: Path, files: Mapping[str, str], message: str) -> None:
    _write(root, files)
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", message)


def _worktree(work: Path, name: str, *, base: str = "main") -> Path:
    path = work / ".worktrees" / name
    git(work, "worktree", "add", "-q", "-b", name, str(path), base)
    return path


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """Main holds O1, O4, lesson 1, B1, a gap and OD-C1. Around it, each worktree under ``work/.worktrees/``:

    - ``pushed`` (local and on origin) adds O2;
    - ``local``, unpushed, in worktree ``local``, adds O3 and OD-C2;
    - worktree ``dirty``, on ``dirty``, stages lesson 2, and holds B2 untracked and OD-C3 uncommitted;
    - ``old`` added O4 as ``O4-old``, was merged, and main renamed it since: no claim, no collision.
    """
    origin = tmp_path / "origin.git"
    git(tmp_path, "init", "-q", "--bare", "-b", "main", str(origin))
    work = tmp_path / "work"
    git(tmp_path, "init", "-q", "-b", "main", str(work))
    git(work, "remote", "add", "origin", str(origin))
    _commit(work, dict([decision("O1", "first"), lesson(1, "one"), backlog_row(1, "row"), gap("a-gap")]), "base")
    _commit(work, {ROADMAP: _roadmap(FIRST)}, "roadmap")
    git(work, "checkout", "-q", "-b", "old")
    _commit(work, dict([decision("O4", "old")]), "old")
    git(work, "checkout", "-q", "main")
    git(work, "merge", "-q", "--no-ff", "-m", "merge old", "old")
    git(work, "mv", "docs/design/decisions/alpha/O4-old.md", "docs/design/decisions/alpha/O4-renamed.md")
    git(work, "commit", "-q", "-m", "rename O4's slug")
    git(work, "push", "-q", "origin", "main", "old")
    git(work, "checkout", "-q", "-b", "pushed")
    _commit(work, dict([decision("O2", "pushed")]), "pushed")
    git(work, "push", "-q", "origin", "pushed")
    git(work, "checkout", "-q", "main")
    git(work, "fetch", "-q", "origin")
    local = _worktree(work, "local")
    _commit(local, {**dict([decision("O3", "local")]), ROADMAP: _roadmap(FIRST, ("OD-C2", "A local item"))}, "local")
    dirty = _worktree(work, "dirty")
    _write(dirty, dict([lesson(2, "staged")]))
    git(dirty, "add", "docs/lessons")
    _write(dirty, {**dict([backlog_row(2, "untracked")]), ROADMAP: _roadmap(FIRST, ("OD-C3", "A dirty item"))})
    return work


def _run(root: Path, *argv: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = cli.main(list(argv), cwd=root, env=isolated_env())
    return code, out.getvalue(), err.getvalue()


def _report(root: Path, *argv: str) -> str:
    """``claimed``'s report, which exits 0: no collision."""
    code, out, err = _run(root, "claimed", *argv)
    assert (code, err) == (0, ""), out + err
    return out


def _held(root: Path, counter: str) -> Any:  # records_claims.Holdings, from a module loaded by file
    every = claims.all_claims(rgit.Git(root, isolated_env())).claims
    return claims.holdings(every, counter)


def _push_main(work: Path, files: Mapping[str, str], message: str) -> None:
    git(work, "checkout", "-q", "main")
    _commit(work, files, message)
    git(work, "push", "-q", "origin", "main")
    git(work, "fetch", "-q", "origin")


# -- the next id and who holds each id ------------------------------------------------------------------------------


@pytest.mark.parametrize(("counter", "want"), [("O", "O5"), ("lesson", "3"), ("B", "B3"), ("OD-C", "OD-C4")])
def test_the_next_id_is_past_every_branch_and_worktree(repo: Path, counter: str, want: str) -> None:
    assert _held(repo, counter).next_id() == want


def test_next_id_prints_the_id_alone_on_stdout_and_the_report_on_stderr(repo: Path) -> None:
    code, out, err = _run(repo, "next-id", "O")
    assert (code, out) == (0, "O5\n")
    assert "held beyond origin/main: O3: O3-local (local)" in err


def test_each_id_beyond_main_is_named_with_who_holds_it(repo: Path) -> None:
    out = _report(repo)
    for line in (
        "held beyond origin/main: O2: O2-pushed (origin/pushed, pushed)",
        "held beyond origin/main: O3: O3-local (local)",
        "held beyond origin/main: 2: 2-staged (worktree .worktrees/dirty (dirty, uncommitted))",
        "held beyond origin/main: B2: B2-untracked (worktree .worktrees/dirty (dirty, uncommitted))",
        "held beyond origin/main: OD-C2: roadmap (local)",
        "held beyond origin/main: OD-C3: roadmap (worktree .worktrees/dirty (dirty, uncommitted))",
    ):
        assert line in out, out
    assert "O1" not in out
    assert "COLLISION" not in out  # old's O4-old is merged into main: renamed since, not a collision


def test_the_report_names_mains_tip_and_what_it_cannot_see(repo: Path) -> None:
    sha = git(repo, "rev-parse", "--short", "origin/main").stdout.strip()
    out = _report(repo, "O")
    assert out.startswith(f"records: origin/main ({sha} of ")
    assert "another machine's branches only once pushed and fetched" in out
    assert "nothing reserves an id: write the record right after" in out


def test_an_id_main_deleted_is_not_handed_out_again(repo: Path) -> None:
    _push_main(repo, dict([decision("O9", "later-deleted")]), "add O9")
    git(repo, "rm", "-q", "docs/design/decisions/alpha/O9-later-deleted.md")
    git(repo, "commit", "-q", "-m", "delete O9")
    git(repo, "push", "-q", "origin", "main")
    git(repo, "fetch", "-q", "origin")
    assert _held(repo, "O").next_id() == "O10"


def test_a_record_committed_on_a_detached_head_is_held(repo: Path) -> None:
    detached = repo / ".worktrees" / "detached"
    git(repo, "worktree", "add", "-q", "--detach", str(detached), "main")
    _commit(detached, dict([decision("O7", "detached")]), "detached")
    out = _report(repo, "O")
    assert "held beyond origin/main: O7: O7-detached (worktree .worktrees/detached (detached HEAD))" in out
    assert _held(repo, "O").next_id() == "O8"


def test_a_record_staged_then_deleted_from_disk_is_still_held(repo: Path) -> None:
    dirty = repo / ".worktrees" / "dirty"
    _write(dirty, dict([lesson(5, "staged-only")]))
    git(dirty, "add", "docs/lessons")
    (dirty / "docs/lessons/5-staged-only.md").unlink()
    assert "5: 5-staged-only (worktree .worktrees/dirty (dirty, uncommitted))" in _report(repo, "lesson")


def test_a_roadmap_item_staged_then_reverted_on_disk_is_still_held(repo: Path) -> None:
    dirty = repo / ".worktrees" / "dirty"
    _write(dirty, {ROADMAP: _roadmap(FIRST, ("OD-C8", "Staged only"))})
    git(dirty, "add", ROADMAP)
    _write(dirty, {ROADMAP: _roadmap(FIRST)})
    assert "OD-C8: roadmap (worktree .worktrees/dirty (dirty, uncommitted))" in _report(repo, "OD-C")


def test_a_worktree_outside_the_main_checkout_is_named_by_its_whole_path(repo: Path) -> None:
    outer = repo.parent / "outer"
    git(repo, "worktree", "add", "-q", "-b", "outer", str(outer), "main")
    _write(outer, dict([decision("O9", "outer")]))
    assert f"O9-outer (worktree {outer} (outer, uncommitted))" in _report(repo, "O")


def test_a_worktree_gone_from_disk_is_reported(repo: Path) -> None:
    gone = _worktree(repo, "gone")
    for path in sorted(gone.rglob("*"), reverse=True):
        path.unlink() if path.is_file() or path.is_symlink() else path.rmdir()
    gone.rmdir()
    assert "records: skipped worktree .worktrees/gone: not on disk" in _report(repo, "lesson")


def test_it_fetches_by_default_and_no_fetch_reads_what_was_last_fetched(repo: Path, tmp_path: Path) -> None:
    other = tmp_path / "other"
    git(tmp_path, "clone", "-q", str(tmp_path / "origin.git"), str(other))
    git(other, "checkout", "-q", "-b", "theirs")
    _commit(other, dict([decision("O7", "theirs")]), "theirs")
    git(other, "push", "-q", "origin", "theirs")
    assert _run(repo, "next-id", "O", "--no-fetch")[1] == "O5\n"
    code, out, err = _run(repo, "next-id", "O")
    assert (code, out) == (0, "O8\n"), err
    assert "fetched now" in err


def test_a_fetch_that_fails_refuses_rather_than_answer_from_stale_refs(repo: Path, tmp_path: Path) -> None:
    git(repo, "remote", "set-url", "origin", str(tmp_path / "unreachable.git"))
    code, out, err = _run(repo, "next-id", "O")
    assert (code, out) == (1, ""), err
    assert "rerun once the fetch can succeed (--no-fetch reads origin as last fetched" in err
    code, out, err = _run(repo, "next-id", "O", "--no-fetch")
    assert (code, out) == (0, "O5\n"), err
    assert "as last fetched: --no-fetch" in err


def test_a_counter_no_record_holds_is_refused(repo: Path) -> None:
    code, out, err = _run(repo, "next-id", "X")
    assert (code, out) == (1, "")
    assert "no record holds counter X; the counters are B, O, OD-C, lesson" in err


# -- collisions ----------------------------------------------------------------------------------------------------


def test_two_lanes_holding_one_id_as_two_records_is_a_collision_and_exits_1(repo: Path) -> None:
    git(repo, "checkout", "-q", "-b", "other")
    _commit(repo, dict([decision("O3", "other")]), "other")
    code, out, _ = _run(repo, "claimed", "O")
    assert code == 1
    assert "COLLISION O3: held as 2 records in 2 lanes:\n    O3-local (local)\n    O3-other (other)\n" in out


def test_a_record_main_renamed_after_a_branch_forked_is_not_a_collision(repo: Path) -> None:
    _push_main(repo, dict([decision("O5", "before")]), "O5")
    git(repo, "checkout", "-q", "-b", "forked")
    _commit(repo, dict([decision("O6", "forked")]), "forked")
    git(repo, "checkout", "-q", "main")
    git(repo, "mv", "docs/design/decisions/alpha/O5-before.md", "docs/design/decisions/alpha/O5-after.md")
    _push_main(repo, {}, "rename O5")
    assert "COLLISION" not in _report(repo, "O")


def test_a_roadmap_item_a_branch_rewords_is_not_a_collision(repo: Path) -> None:
    git(repo, "checkout", "-q", "-b", "reword")
    _commit(repo, {ROADMAP: _roadmap(("OD-C1", "Reworded, and **Done**"), ("OD-C9", "New"))}, "reword")
    out = _report(repo, "OD-C")
    assert "COLLISION" not in out
    assert "held beyond origin/main: OD-C9: roadmap (reword)" in out


def test_one_lane_holding_an_id_under_two_names_is_a_rename_not_a_collision(repo: Path) -> None:
    local = repo / ".worktrees" / "local"
    git(local, "mv", "docs/design/decisions/alpha/O3-local.md", "docs/design/decisions/alpha/O3-retitled.md")
    assert "COLLISION" not in _report(repo, "O")


def test_a_branch_carrying_mains_own_record_is_not_a_collision(repo: Path) -> None:
    git(repo, "checkout", "-q", "--orphan", "squashed")
    git(repo, "rm", "-q", "-r", "--cached", ".")
    _commit(repo, dict([decision("O1", "first")]), "a branch whose history main doesn't share")
    out = _report(repo, "O")
    assert "COLLISION" not in out
    assert "O1" not in out  # main holds O1, so it isn't beyond main


def test_a_worktree_holding_mains_id_as_another_record_is_a_collision(repo: Path) -> None:
    _write(repo / ".worktrees" / "dirty", dict([decision("O1", "draft")]))
    code, out, _ = _run(repo, "claimed", "O")
    assert code == 1
    assert "O1-draft (worktree .worktrees/dirty (dirty, uncommitted))\n    O1-first (origin/main)\n" in out


# -- the scan only reads; the fetch writes only origin's refs ----------------------------------------------------------


def _snapshot(*roots: Path) -> dict[str, tuple[int, int]]:
    """Every file and directory under the roots, with its size and modification time in nanoseconds."""
    out = {}
    for root in roots:
        for dirpath, dirnames, filenames in os.walk(root):
            for name in [*dirnames, *filenames]:
                st = (Path(dirpath) / name).lstat()
                out[str(Path(dirpath) / name)] = (st.st_size, st.st_mtime_ns)
    return out


def test_reading_writes_nothing_in_any_worktree_or_the_repository(repo: Path) -> None:
    roots = (repo, repo.parent / "origin.git")  # the worktrees are under repo/.worktrees, their git in repo/.git
    before = _snapshot(*roots)
    _report(repo, "--no-fetch")
    assert _snapshot(*roots) == before


def test_the_default_fetch_writes_only_origins_refs_and_objects(repo: Path, tmp_path: Path) -> None:
    other = tmp_path / "other"
    git(tmp_path, "clone", "-q", str(tmp_path / "origin.git"), str(other))
    _commit(other, dict([decision("O7", "theirs")]), "theirs")
    git(other, "push", "-q", "origin", "HEAD:theirs")
    roots = (repo, repo.parent / "origin.git")
    before = _snapshot(*roots)
    _report(repo)
    after = _snapshot(*roots)
    changed = {p for p in before.keys() | after.keys() if before.get(p) != after.get(p)}
    gitdir = repo / ".git"
    allowed = (
        gitdir / "FETCH_HEAD",
        gitdir / "refs" / "remotes",
        gitdir / "objects",
        gitdir / "logs" / "refs" / "remotes",
    )
    assert changed, "the fetch brought nothing: the test reaches no write"
    assert all(any(Path(p) == a or Path(p).is_relative_to(a) for a in allowed) for p in changed), sorted(changed)


def test_reading_drops_a_git_dir_that_points_elsewhere(repo: Path, tmp_path: Path) -> None:
    stray = tmp_path / "stray"
    git(tmp_path, "init", "-q", str(stray))
    env = isolated_env(GIT_DIR=str(stray / ".git"), GIT_WORK_TREE=str(stray), GIT_INDEX_FILE=str(stray / "x"))
    dirty = repo / ".worktrees" / "dirty"
    (dirty / "docs/lessons/2-staged.md").unlink()  # held by the index alone: only dirty's own git can see it
    own = claims.reading(rgit.Git(repo, env), dirty)
    found, _ = claims.uncommitted_claims(own, claims.Holder("dirty", "dirty"), "0" * 40)
    assert {c.ident for c in found} >= {"2", "B2", "OD-C3"}


# -- the pieces ----------------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("rel", "want"),
    [
        ("docs/design/decisions/alpha/O193-a-slug.md", ("O", 193, "O193")),
        ("docs/design/decisions/alpha/O7a-a-slug.md", ("O", 7, "O7a")),
        ("docs/design/decisions/alpha/PH2-S2-option-c.md", ("PH2-S", 2, "PH2-S2")),
        ("docs/lessons/72-a-lesson.md", ("lesson", 72, "72")),
        ("docs/standards_backlog/B72-a-row.md", ("B", 72, "B72")),
        ("docs/design/decisions/alpha/a-slug-id.md", None),
        ("docs/known_gaps/a-gap.md", None),
        ("docs/lessons/no-number.md", None),
        ("docs/lessons/_header.md", None),
        ("docs/notes.md", None),
    ],
)
def test_a_file_name_gives_its_records_id(rel: str, want: tuple[str, int, str] | None) -> None:
    assert records.id_of_file(rel) == want


@pytest.mark.parametrize("item", [decision("O7a", "x"), decision("PH2-S2", "y"), lesson(9, "z"), backlog_row(3, "w")])
def test_id_of_file_inverts_file_name(item: tuple[str, str]) -> None:
    rel, text = item
    found = records.id_of_file(rel)
    assert found is not None
    assert found[2] == str(records.read_record(rel, text).id)


def test_texts_at_reads_files_and_refuses_a_spec_with_a_newline(repo: Path) -> None:
    git_ = rgit.Git(repo, isolated_env())
    missing, roadmap = git_.texts_at(["HEAD:no/such.md", f"HEAD:{ROADMAP}"])
    assert missing is None
    assert roadmap is not None
    assert roadmap.startswith("# Roadmap")
    assert git_.texts_at([]) == []
    with pytest.raises(ValueError, match="holds a newline"):
        git_.texts_at(["HEAD:a\nHEAD:b"])


# -- delta round 1: main's lane, removed roadmap rows, exit codes, one repository, dates ----------------------------


def test_the_main_checkout_and_a_local_main_ahead_are_held_beyond_origin_main(repo: Path) -> None:
    _commit(repo, dict([decision("O7", "unpushed")]), "local main, not pushed")
    _write(repo, dict([decision("O8", "draft")]))
    out = _report(repo, "O")
    assert "held beyond origin/main: O7: O7-unpushed (main)" in out, out
    assert "held beyond origin/main: O8: O8-draft (worktree . (main, uncommitted))" in out, out
    assert _held(repo, "O").next_id() == "O9"


def test_the_main_checkout_reusing_an_id_of_origin_main_is_a_collision(repo: Path) -> None:
    _write(repo, dict([decision("O1", "again")]))
    code, out, _ = _run(repo, "claimed", "O")
    assert code == 1
    assert "COLLISION O1: held as 2 records in 2 lanes:" in out, out


def test_a_roadmap_item_main_deleted_is_not_handed_out_again(repo: Path) -> None:
    _push_main(repo, {ROADMAP: _roadmap(FIRST, ("OD-C9", "Added, then dropped"))}, "add OD-C9")
    _push_main(repo, {ROADMAP: _roadmap(FIRST)}, "drop OD-C9")
    assert _held(repo, "OD-C").next_id() == "OD-C10"


def test_next_id_prints_the_id_and_exits_1_when_its_counter_has_a_collision(repo: Path) -> None:
    _write(repo / ".worktrees" / "local", dict([decision("O2", "clash")]))
    code, out, err = _run(repo, "next-id", "O")
    assert (code, out) == (1, "O5\n")
    assert "COLLISION O2" in err


def test_the_header_reads_the_repository_the_scan_reads(repo: Path, tmp_path: Path) -> None:
    stray = tmp_path / "stray"
    git(tmp_path, "init", "-q", str(stray))
    tip = git(repo, "log", "-1", "--format=%h of %cs", "origin/main").stdout.strip()
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        cli.main(["claimed", "O"], cwd=repo, env=isolated_env(GIT_DIR=str(stray / ".git")))
    assert f"records: origin/main ({tip}, fetched now)" in out.getvalue(), out.getvalue() + err.getvalue()


def test_each_holder_beyond_main_is_dated_and_none_is_dropped_for_its_age(repo: Path) -> None:
    dirty = repo / ".worktrees" / "dirty"
    for rel in ("docs/lessons/2-staged.md", "docs/standards_backlog/B2-untracked.md", ROADMAP):
        os.utime(dirty / rel, (978307200, 978307200))  # 2001-01-01, UTC
    local = git(repo, "log", "-1", "--format=%cs", "local").stdout.strip()
    out = _report(repo)
    assert f"records: local last changed {local}" in out, out
    assert "records: worktree .worktrees/dirty (dirty, uncommitted) last changed 2001-01-01" in out, out
    assert "held beyond origin/main: B2: B2-untracked (worktree .worktrees/dirty (dirty, uncommitted))" in out
    assert "origin/main last changed" not in out


def test_a_record_staged_then_deleted_from_disk_has_no_date(repo: Path) -> None:
    dirty = repo / ".worktrees" / "dirty"
    git(dirty, "checkout", "-q", "--", ROADMAP)
    (dirty / "docs/standards_backlog/B2-untracked.md").unlink()
    (dirty / "docs/lessons/2-staged.md").unlink()
    own = claims.reading(rgit.Git(repo, isolated_env()), dirty)
    head = git(dirty, "rev-parse", "HEAD").stdout.strip()
    found, when = claims.uncommitted_claims(own, claims.Holder("dirty", "dirty"), head)
    assert ([c.ident for c in found], when) == (["2"], "date unknown")


# -- delta round 2: the root under GIT_DIR, signatures in log, roadmap items held by id ------------------------------


def test_a_git_dir_from_a_subdirectory_does_not_hide_the_committed_records(repo: Path, tmp_path: Path) -> None:
    stray = tmp_path / "stray"
    git(tmp_path, "init", "-q", str(stray))
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = cli.main(["next-id", "O"], cwd=repo / "docs", env=isolated_env(GIT_DIR=str(stray / ".git")))
    assert (code, out.getvalue()) == (0, "O5\n"), err.getvalue()


def test_every_log_the_claims_parse_leaves_out_signatures() -> None:
    root = Path(__file__).resolve().parents[1] / "scripts"
    for name in ("records_claims.py", "records_cli.py"):
        calls = [ln for ln in (root / name).read_text().splitlines() if 'run("log"' in ln]
        assert calls, name
        assert all('"--no-show-signature"' in ln for ln in calls), (name, calls)


def test_two_branches_adding_one_roadmap_id_are_listed_not_flagged(repo: Path) -> None:
    for branch, title in (("one", "First take"), ("two", "Second take")):
        git(repo, "checkout", "-q", "-b", branch, "main")
        _commit(repo, {ROADMAP: _roadmap(FIRST, ("OD-C9", title))}, branch)
    out = _report(repo, "OD-C")  # held by id alone: the merge's conflict and check_roadmap_ids catch the second
    assert "held beyond origin/main: OD-C9: roadmap (one, two)" in out, out
    assert _held(repo, "OD-C").next_id() == "OD-C10"
