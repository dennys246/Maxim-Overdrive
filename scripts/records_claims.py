"""Who holds each record id now: ``origin/main``, every branch and detached worktree, and every worktree's
uncommitted records.

O177 mints an id "after ``git fetch origin`` and a check of every open branch", but sessions checked ``origin`` alone,
and the three collisions of 2026-12-17 each involved an id committed on a local, unpushed branch in another worktree.
This module reads what such a check needs, from this repository's git and each worktree's directory:

- ``origin/main``: every id at its tip and every id it ever added or removed a roadmap row of, so an id main deleted
  is not handed out again;
- each branch, local or remote-tracking, and each detached worktree's ``HEAD``, that main doesn't contain: every
  record and roadmap item it holds (any name main ever gave an id is main's record, so one main renamed since, or a
  branch carrying main's records, is not a second record);
- each worktree's staged and uncommitted records: the names in its index or on its disk that its ``HEAD`` lacks, and
  the roadmap items its index or disk holds that its ``HEAD`` doesn't.

What it can't do: it doesn't make anyone run it (O200 makes that the rule, records_layout §5), and it closes no race.
Two sessions that run it before either writes its record get the same id; an id shows to sessions on this machine once
its file is on disk, so write the record right after. Branches another machine pushed show only once fetched, which
the command does first unless told ``--no-fetch``. The generated index's conflict and ``renumber`` (records_layout §5)
still settle what slips through.

Ids come from record file names (``records.id_of_file``), which ``records.read_record`` holds equal to each record's id,
and from roadmap rows (``lint_ids.roadmap_items``). A **counter** is what one series of ids counts in: ``lesson``,
``B``, a decision prefix (``O``, ``PH2-S``) or a roadmap prefix (``OD-C``). A **lane** is one line of work:
``origin/main``; a branch with its remote-tracking copy and its worktree (a local ``main`` and the main checkout are a
branch's lane like any other); or a detached worktree. Two lanes holding one id as different records is a collision; one
lane holding it under two names is a rename. Each holder but ``origin/main`` is dated: a commit by its committer date,
uncommitted work by its newest file's time (UTC), so a stale holder shows as one; nothing is dropped for its age. A
roadmap item is held by its id alone: its row's text is edited in place, so no name tells a second item from the same
one edited, and no ``OD-`` id is reported as a collision. ``next_id`` is still past every one, and two branches adding a
row of one id meet in one file at the merge, where ``lint_ids.check_roadmap_ids`` refuses the second.

It only reads (the command's fetch, in ``records_cli.claimed``, is the one write). Git runs with
``GIT_OPTIONAL_LOCKS=0``, so no command refreshes another worktree's index, and without the variables that point git at
a repository (``GIT_DIR`` and the like), so each worktree's git is its own.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from lint_ids import ROADMAP, roadmap_items
from records import id_of_file
from records_git import Git
from records_tree import ROOTS

MAIN = "origin/main"
_UNBORN = "0" * 40
_ROADMAP_ID = re.compile(r"(OD-[A-Z]+)(\d+)[a-z]?")
_REPOSITORY_ENV = frozenset(
    {"GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY",
     "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_NAMESPACE"}
)  # fmt: skip


@dataclass(frozen=True, order=True)
class Claim:
    """One holder's hold on an id: its counter and number, the id, what holds it (a record's file name, or
    ``roadmap``), who (``origin/main``, a branch, or a worktree's work) and the lane that holder works in."""

    counter: str
    number: int
    ident: str
    record: str
    holder: str
    lane: str


@dataclass(frozen=True)
class Holder:
    """A source of claims: its name, its lane, and the commit it holds (None for a worktree's uncommitted work)."""

    name: str
    lane: str
    commit: str | None = None


@dataclass(frozen=True)
class Survey:
    """Every claim, a note for each worktree that couldn't be read, and each holder's date but ``origin/main``'s."""

    claims: list[Claim]
    notes: list[str]
    dates: dict[str, str]


def reading(git: Git, root: Path | None = None) -> Git:
    """``git``, or a worktree's own at ``root``, made to read only (see the module's docstring)."""
    env = {k: v for k, v in git.env.items() if k not in _REPOSITORY_ENV} | {"GIT_OPTIONAL_LOCKS": "0"}
    return Git(root or git.root, env)


def record_claims(names: Iterable[str], holder: Holder) -> list[Claim]:
    found = ((id_of_file(rel), rel) for rel in names)
    return [Claim(*i, Path(rel).stem, holder.name, holder.lane) for i, rel in found if i is not None]


def row_ids(text: str | None) -> dict[str, tuple[str, int]]:
    """Each roadmap item's id in ``text``, with its counter and number."""
    out = {}
    for ident, _, _ in roadmap_items(text or ""):
        m = _ROADMAP_ID.fullmatch(ident)
        assert m is not None  # roadmap_items yields only ids of this shape
        out[ident] = (m.group(1), int(m.group(2)))
    return out


def _row_claims(idents: Iterable[str], rows: Mapping[str, tuple[str, int]], holder: Holder) -> list[Claim]:
    return [Claim(*rows[i], i, "roadmap", holder.name, holder.lane) for i in sorted(idents)]


def main_claims(git: Git) -> list[Claim]:
    """What ``origin/main`` holds: every record at its tip and every one it ever added, and its roadmap's items."""
    holder = Holder(MAIN, MAIN, MAIN)
    ever = git.run(
        "log", "--no-show-signature", "--format=", "--name-only", "--no-renames", "--diff-filter=A", MAIN, "--", *ROOTS
    )
    names = set(git.names_at(MAIN, ROOTS)) | set(filter(None, ever.splitlines()))
    rows = row_ids(git.texts_at([f"{MAIN}:{ROADMAP}"])[0]) | _removed_rows(git)
    return record_claims(sorted(names), holder) + _row_claims(rows, rows, holder)


def _removed_rows(git: Git) -> dict[str, tuple[str, int]]:
    """Each roadmap item a commit in main's history removed a row of (a reworded row too), so an item main deleted
    is not handed out again. One diff of the history, not every version: a row a merge's resolution alone removed is
    not seen."""
    diff = git.run(
        "log", "--no-show-signature", "-p", "-U0", "--no-color", "--no-ext-diff", "--format=", MAIN, "--", ROADMAP
    )
    return row_ids("\n".join(ln[1:] for ln in diff.splitlines() if ln.startswith("-") and not ln.startswith("---")))


def commit_claims(git: Git, holder: Holder) -> list[Claim]:
    """What ``holder``'s commit holds: its records and its roadmap's items."""
    assert holder.commit is not None
    rows = row_ids(git.texts_at([f"{holder.commit}:{ROADMAP}"])[0])
    return record_claims(git.names_at(holder.commit, ROOTS), holder) + _row_claims(rows, rows, holder)


def uncommitted_claims(git: Git, holder: Holder, head: str) -> tuple[list[Claim], str]:
    """What a worktree (``git`` is its own) holds that its ``head`` doesn't: staged or uncommitted records, and
    roadmap items its index or disk has; and the date its newest such file changed on disk."""
    root = git.root
    committed = set(git.names_at(head, ROOTS)) if head != _UNBORN else set()
    staged = set(filter(None, git.run("ls-files", "-z", "--", *ROOTS).split("\0")))
    on_disk = {p.relative_to(root).as_posix() for prefix in ROOTS for p in (root / prefix).rglob("*.md")}
    head_text, index_text = git.texts_at([f"{head}:{ROADMAP}", f":{ROADMAP}"])
    disk = root / ROADMAP
    rows = row_ids(index_text) | row_ids(disk.read_text(encoding="utf-8") if disk.is_file() else None)
    new_rows = set(rows) - set(row_ids(head_text))
    new = sorted((staged | on_disk) - committed)
    changed = [root / rel for rel in new] + ([disk] if new_rows else [])
    return record_claims(new, holder) + _row_claims(new_rows, rows, holder), _newest(changed)


def _newest(paths: Iterable[Path]) -> str:
    """The UTC date the newest of ``paths`` on disk changed, or ``date unknown`` (a record staged and deleted)."""
    times = [p.stat().st_mtime for p in paths if p.is_file()]
    return datetime.fromtimestamp(max(times), UTC).date().isoformat() if times else "date unknown"


def all_claims(git: Git) -> Survey:
    """Every claim, a note for each worktree that couldn't be read (gone from disk, or bare), and each holder's
    date."""
    git = reading(git)
    has_main = git.ok("rev-parse", "-q", "--verify", f"refs/remotes/{MAIN}")
    claims = main_claims(git) if has_main else []
    dates = {}
    for name, sha, date in git.refs(not_merged_into=MAIN if has_main else None):
        claims += commit_claims(git, Holder(name, name.removeprefix("origin/"), sha))
        dates[name] = date
    worktrees, notes = _worktrees(git)
    for wt, label in worktrees:
        found, wt_dates = _worktree_claims(git, wt, label, has_main)
        claims += found
        dates |= wt_dates
    return Survey(sorted(set(claims)), notes, dates)


def _worktrees(git: Git) -> tuple[list[tuple[dict[str, str], str]], list[str]]:
    """Each readable worktree with its label (its path from the main checkout's, when inside it), and a note for
    each one that isn't readable."""
    found = git.worktrees()
    main_root = Path(found[0]["worktree"]) if found else git.root
    out, notes = [], []
    for wt in found:
        path = Path(wt["worktree"])
        label = (path.relative_to(main_root).as_posix() or ".") if path.is_relative_to(main_root) else str(path)
        if "bare" in wt or "prunable" in wt or not path.is_dir():
            notes.append(f"skipped worktree {label}: {'bare' if 'bare' in wt else 'not on disk'}")
        else:
            out.append((wt, label))
    return out, notes


def _worktree_claims(git: Git, wt: Mapping[str, str], label: str, has_main: bool) -> tuple[list[Claim], dict[str, str]]:
    """A worktree's uncommitted work, and, on a detached ``HEAD`` main doesn't contain, what that ``HEAD`` added
    (no branch holds it); with each holder's date."""
    branch = wt.get("branch", "").removeprefix("refs/heads/")
    lane, head = branch or f"worktree {label}", wt.get("HEAD", _UNBORN)
    out, dates = [], {}
    if not branch and head != _UNBORN and not (has_main and git.ok("merge-base", "--is-ancestor", head, MAIN)):
        detached = Holder(f"worktree {label} (detached HEAD)", lane, head)
        out += commit_claims(git, detached)
        dates[detached.name] = git.run("log", "-1", "--no-show-signature", "--format=%cs", head).strip()
    holder = Holder(f"worktree {label} ({branch or 'detached'}, uncommitted)", lane)
    found, dates[holder.name] = uncommitted_claims(reading(git, Path(wt["worktree"])), holder, head)
    return out + found, dates


@dataclass(frozen=True)
class Holdings:
    """The claims of one counter, read: who holds each id beyond main, which ids two lanes hold, and the next."""

    counter: str
    claims: tuple[Claim, ...]

    def beyond_main(self) -> dict[str, list[Claim]]:
        on_main = {c.ident for c in self.claims if c.lane == MAIN}
        return self._by_id(c for c in self.claims if c.ident not in on_main)

    def collisions(self) -> dict[str, list[Claim]]:
        """Ids two lanes hold as different records. One lane holding an id under two names (a record renamed), or a
        branch carrying a name main gave the id (main's record, renamed since or not), is not a collision."""
        return {i: found for i, cs in self._by_id(self.claims).items() if (found := _colliding(cs))}

    def next_id(self) -> str:
        n = max((c.number for c in self.claims), default=0) + 1
        return str(n) if self.counter == "lesson" else f"{self.counter}{n}"

    @staticmethod
    def _by_id(claims: Iterable[Claim]) -> dict[str, list[Claim]]:
        out: dict[str, list[Claim]] = {}
        for c in claims:
            out.setdefault(c.ident, []).append(c)
        return out


def _colliding(claims: list[Claim]) -> list[Claim]:
    """The claims of one id that collide, or none: a lane holding it as a record main never held while main holds
    it, or two lanes besides main holding it as different records. Any name main ever gave the id is main's record, so
    a branch carrying one is main's copy and drops out."""
    mains = [c for c in claims if c.lane == MAIN]
    others = [c for c in claims if c.lane != MAIN and c.record not in {m.record for m in mains}]
    if mains and others:
        return mains + others
    if any(a.lane != b.lane and a.record != b.record for a in others for b in others):
        return others
    return []


def holdings(claims: Iterable[Claim], counter: str) -> Holdings:
    return Holdings(counter, tuple(sorted(c for c in claims if c.counter == counter)))


def _holders(claims: list[Claim]) -> list[str]:
    """Each record an id's claims hold, with who holds it: ``origin/main`` alone where main holds it."""
    by_record: dict[str, list[str]] = {}
    for c in claims:
        by_record.setdefault(c.record, []).append(c.holder)
    return [
        f"{record} ({MAIN if MAIN in holders else ', '.join(sorted(set(holders)))})"
        for record, holders in sorted(by_record.items())
    ]


def render(held: Holdings) -> list[str]:
    """The lines that report one counter: its next free id first, then who holds each id beyond main, then each id
    two lanes hold."""
    lines = [f"{held.counter}: next free {held.next_id()}"]
    beyond = held.beyond_main()
    for ident in sorted(beyond, key=lambda i: (beyond[i][0].number, i)):
        lines += [f"  held beyond {MAIN}: {ident}: {h}" for h in _holders(beyond[ident])]
    for ident, claims in sorted(held.collisions().items(), key=lambda kv: (kv[1][0].number, kv[0])):
        records, lanes = len({c.record for c in claims}), len({c.lane for c in claims})
        lines.append(f"  COLLISION {ident}: held as {records} records in {lanes} lanes:")
        lines += [f"    {h}" for h in _holders(claims)]
    return lines


def render_dates(held: Iterable[Holdings], dates: Mapping[str, str]) -> list[str]:
    """When each holder the reports name beyond ``origin/main`` last changed, so a stale one shows as stale."""
    named = {c.holder for h in held for cs in (*h.beyond_main().values(), *h.collisions().values()) for c in cs}
    return [f"records: {name} last changed {dates[name]}" for name in sorted(named - {MAIN})]
