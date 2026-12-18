"""Who holds each record id (``scripts/records_claims.py``): main, every branch main doesn't contain, and every
worktree's staged and uncommitted records, read without writing.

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
from tests._records import backlog_row, claims, cli, decision, gap, lesson, rgit

ROADMAP = "docs/roadmap.md"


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
    - ``local``, unpushed, in worktree ``wt-local``, adds O3 and OD-C2;
    - ``wt-dirty``, on ``dirty``, stages lesson 2, and holds B2 untracked and OD-C3 uncommitted;
    - ``old`` added O4 as ``O4-old``, was merged, and main renamed it since: no claim, no collision.
    """
    origin = tmp_path / "origin.git"
    git(tmp_path, "init", "-q", "--bare", "-b", "main", str(origin))
    work = tmp_path / "work"
    git(tmp_path, "init", "-q", "-b", "main", str(work))
    git(work, "remote", "add", "origin", str(origin))
    _commit(work, dict([decision("O1", "first"), lesson(1, "one"), backlog_row(1, "row"), gap("a-gap")]), "base")
    _commit(work, {ROADMAP: _roadmap(("OD-C1", "The first item"))}, "roadmap")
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
    first = ("OD-C1", "The first item")
    _commit(local, {**dict([decision("O3", "local")]), ROADMAP: _roadmap(first, ("OD-C2", "A local item"))}, "local")
    dirty = _worktree(work, "dirty")
    _write(dirty, dict([lesson(2, "staged")]))
    git(dirty, "add", "docs/lessons")
    _write(dirty, {**dict([backlog_row(2, "untracked")]), ROADMAP: _roadmap(first, ("OD-C3", "A dirty item"))})
    return work


def _report(root: Path, *argv: str) -> tuple[int, str]:
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = cli.main(list(argv), cwd=root, env=isolated_env())
    return code, out.getvalue()


def _held(root: Path, series: str) -> Any:  # records_claims.Holdings, from a module loaded by file
    every, _ = claims.all_claims(rgit.Git(root, isolated_env()))
    return claims.holdings(every, series)


@pytest.mark.parametrize(("series", "want"), [("O", "O5"), ("lesson", "3"), ("B", "B3"), ("OD-C", "OD-C4")])
def test_the_next_id_is_past_every_branch_and_worktree(repo: Path, series: str, want: str) -> None:
    assert _held(repo, series).next_id() == want


def test_each_id_beyond_main_is_named_with_who_holds_it(repo: Path) -> None:
    code, out = _report(repo, "claimed")
    assert code == 0
    for line in (
        "held beyond origin/main: O2: O2-pushed (origin/pushed, pushed)",
        "held beyond origin/main: O3: O3-local (local)",
        "held beyond origin/main: 2: 2-staged (worktree .worktrees/dirty (dirty, uncommitted))",
        "held beyond origin/main: B2: B2-untracked (worktree .worktrees/dirty (dirty, uncommitted))",
        "held beyond origin/main: OD-C2: A local item (local)",
        "held beyond origin/main: OD-C3: A dirty item (worktree .worktrees/dirty (dirty, uncommitted))",
    ):
        assert line in out, out
    assert "O1" not in out
    assert "COLLISION" not in out  # old's O4-old is merged into main: renamed since, not a collision


def test_a_record_staged_then_deleted_from_disk_is_still_held(repo: Path) -> None:
    dirty = repo / ".worktrees" / "dirty"
    _write(dirty, dict([lesson(5, "staged-only")]))
    git(dirty, "add", "docs/lessons")
    (dirty / "docs/lessons/5-staged-only.md").unlink()
    assert "5: 5-staged-only (worktree .worktrees/dirty (dirty, uncommitted))" in _report(repo, "claimed", "lesson")[1]


def test_a_worktree_outside_the_main_checkout_is_named_by_its_whole_path(repo: Path) -> None:
    outer = repo.parent / "outer"
    git(repo, "worktree", "add", "-q", "-b", "outer", str(outer), "main")
    _write(outer, dict([decision("O9", "outer")]))
    assert f"O9-outer (worktree {outer} (outer, uncommitted))" in _report(repo, "next-id", "O")[1]


def test_two_records_holding_one_id_are_a_collision_naming_both(repo: Path) -> None:
    git(repo, "checkout", "-q", "-b", "other")
    _commit(repo, dict([decision("O3", "other")]), "other")
    code, out = _report(repo, "next-id", "O")
    assert code == 0
    assert "COLLISION O3: held by 2 records:\n    O3-local (local)\n    O3-other (other)\n" in out


def test_a_branch_carrying_mains_record_is_named_as_main(repo: Path) -> None:
    _write(repo / ".worktrees" / "dirty", dict([decision("O1", "draft")]))
    out = _report(repo, "next-id", "O")[1]
    assert "O1-draft (worktree .worktrees/dirty (dirty, uncommitted))\n    O1-first (origin/main)\n" in out


def test_a_detached_worktree_and_one_gone_from_disk_are_reported(repo: Path) -> None:
    detached = repo / ".worktrees" / "detached"
    git(repo, "worktree", "add", "-q", "--detach", str(detached), "main")
    _write(detached, dict([lesson(7, "detached")]))
    gone = _worktree(repo, "gone")
    for path in sorted(gone.rglob("*"), reverse=True):
        path.unlink() if path.is_file() or path.is_symlink() else path.rmdir()
    gone.rmdir()
    out = _report(repo, "claimed", "lesson")[1]
    assert "7-detached (worktree .worktrees/detached (detached, uncommitted))" in out
    assert "records: skipped worktree .worktrees/gone: not on disk" in out


def test_fetch_reads_what_another_clone_pushed(repo: Path, tmp_path: Path) -> None:
    other = tmp_path / "other"
    git(tmp_path, "clone", "-q", str(tmp_path / "origin.git"), str(other))
    git(other, "checkout", "-q", "-b", "theirs")
    _commit(other, dict([decision("O7", "theirs")]), "theirs")
    git(other, "push", "-q", "origin", "theirs")
    assert "O: next free O5" in _report(repo, "next-id", "O")[1]
    assert "O: next free O8" in _report(repo, "next-id", "O", "--fetch")[1]


def test_a_series_no_record_holds_is_refused(repo: Path) -> None:
    code, out = _report(repo, "next-id", "X")
    assert code == 1
    assert "no record holds series X; the series are B, O, OD-C, lesson" in out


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
    assert _report(repo, "claimed")[0] == 0
    assert _snapshot(*roots) == before


def test_reading_drops_a_git_dir_that_points_elsewhere(repo: Path, tmp_path: Path) -> None:
    stray = tmp_path / "stray"
    git(tmp_path, "init", "-q", str(stray))
    env = isolated_env(GIT_DIR=str(stray / ".git"), GIT_WORK_TREE=str(stray), GIT_INDEX_FILE=str(stray / "x"))
    dirty = repo / ".worktrees" / "dirty"
    (dirty / "docs/lessons/2-staged.md").unlink()  # held by the index alone: only dirty's own git can see it
    worktree = {"worktree": str(dirty), "HEAD": "0" * 40, "branch": "refs/heads/dirty"}
    found = claims.worktree_claims(rgit.Git(repo, env), worktree, "dirty")
    assert {c.ident for c in found} >= {"2", "B2", "OD-C3"}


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
    found = claims.record_claim(rel, "h")
    assert (found.series, found.number, found.ident) == want if found else want is None


def test_a_roadmap_row_is_held_by_its_id_and_title_not_its_status() -> None:
    text = "| OD-C2 | A title that runs on for more than eight words in all | open |\n| OD-C3 |"
    assert [(c.ident, c.record) for c in claims.row_claims(text, "h")] == [
        ("OD-C2", "A title that runs on for more than"),
        ("OD-C3", ""),
    ]


def test_texts_at_gives_none_for_a_path_git_has_not(repo: Path) -> None:
    git_ = rgit.Git(repo, isolated_env())
    missing, roadmap = git_.texts_at(["HEAD:no/such.md", f"HEAD:{ROADMAP}"])
    assert missing is None
    assert roadmap is not None
    assert roadmap.startswith("# Roadmap")
    assert git_.texts_at([]) == []
