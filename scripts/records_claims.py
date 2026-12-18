"""Who holds each record id now: ``origin/main``, every branch, and every worktree's uncommitted records.

O177 mints an id "after ``git fetch origin`` and a check of every open branch", but sessions checked ``origin`` alone,
and three collisions on one day were ids committed on local, unpushed branches in other worktrees. This module does
the whole check. It reads, from this repository's git and each worktree's directory:

- ``origin/main`` and every local and remote-tracking branch it doesn't contain, as last fetched;
- every worktree's staged and uncommitted records: the names in its index or on its disk that its ``HEAD`` lacks, and
  the roadmap rows its index or disk holds that its ``HEAD`` doesn't.

Ids come from record file names, which ``records.read_record`` holds equal to the record's id, so no record is
parsed; Phase 3 items come from roadmap rows (``lint_ids.roadmap_items``). A **series** is what one counter numbers:
``lesson``, ``B``, a decision prefix (``O``, ``D``, ``PH2-S``) or a roadmap prefix (``OD-C``).

It only reads. Git runs with ``GIT_OPTIONAL_LOCKS=0``, so no status refresh writes another worktree's index, and
without ``GIT_DIR``, ``GIT_WORK_TREE`` or ``GIT_INDEX_FILE``, so each worktree's git is its own.
"""

from __future__ import annotations

import re
from collections import defaultdict
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from lint_ids import ROADMAP, roadmap_items
from records import family_of
from records_fields import NUMBERED_ID
from records_git import Git
from records_tree import ROOTS

MAIN = "origin/main"
_UNBORN = "0" * 40
_LESSON = re.compile(r"(\d+)-")
_ROADMAP_SERIES = re.compile(r"(OD-[A-Z]+)(\d+)([a-z]?)")
_WORKTREE_ENV = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE")


@dataclass(frozen=True, order=True)
class Claim:
    """One holder's hold on an id: the series and number it counts in, the id, what holds it (a record's file name
    or a roadmap row) and who (a branch, or a worktree's uncommitted work)."""

    series: str
    number: int
    ident: str
    record: str
    holder: str


def reading(git: Git, root: Path | None = None) -> Git:
    """``git``, or a worktree's own at ``root``, made to read only (see the module's docstring)."""
    env = {k: v for k, v in git.env.items() if k not in _WORKTREE_ENV} | {"GIT_OPTIONAL_LOCKS": "0"}
    return Git(root or git.root, env)


def record_claim(rel: str, holder: str) -> Claim | None:
    """The claim a record file at repository path ``rel`` makes, or None: not a record, a Known gap (its id is its
    slug), or a decision whose id is a slug."""
    family = family_of(rel)
    if family is None or family.name == "gaps":
        return None
    stem = PurePosixPath(rel).name.removesuffix(".md")
    if family.name == "lessons":
        m = _LESSON.match(stem)
        return Claim("lesson", int(m.group(1)), m.group(1), stem, holder) if m else None
    heads = [stem[:i] for i, c in enumerate(stem) if c == "-" and NUMBERED_ID.fullmatch(stem[:i])]
    if not heads:
        return None
    m = NUMBERED_ID.fullmatch(heads[-1])  # the longest: ``PH2-S2-a-slug`` is PH2-S2, not PH2
    assert m is not None
    return Claim(m.group(1), int(m.group(2)), heads[-1], stem, holder)


def row_claims(text: str, holder: str) -> list[Claim]:
    """The claims a roadmap's rows make. A row is held by its id and its title cell, so a row whose status is edited
    later still reads as the same item."""
    out = []
    for ident, _, row in roadmap_items(text):
        m = _ROADMAP_SERIES.fullmatch(ident)
        assert m is not None
        title = row.split("|")[2].strip() if row.count("|") > 2 else ""
        out.append(Claim(m.group(1), int(m.group(2)), ident, " ".join(title.split()[:8]), holder))
    return out


def ref_claims(git: Git) -> list[Claim]:
    """What ``origin/main`` and every branch it doesn't contain hold, as last fetched. A branch main contains can
    claim nothing new: its records are main's, or were renamed on main since."""
    has_main = git.ok("rev-parse", "-q", "--verify", f"refs/remotes/{MAIN}")
    refs = git.refs(not_merged_into=MAIN if has_main else None)
    refs += [(MAIN, git.run("rev-parse", f"refs/remotes/{MAIN}").strip())] if has_main else []
    roadmaps = git.texts_at([f"{sha}:{ROADMAP}" for _, sha in refs])
    out: list[Claim] = []
    for (name, sha), roadmap in zip(refs, roadmaps, strict=True):
        out += [c for rel in git.names_at(sha, ROOTS) if (c := record_claim(rel, name)) is not None]
        out += row_claims(roadmap or "", name)
    return out


def worktree_claims(git: Git, worktree: Mapping[str, str], label: str) -> list[Claim]:
    """What a worktree holds that its ``HEAD`` doesn't: staged or uncommitted records and roadmap rows."""
    root = Path(worktree["worktree"])
    own = reading(git, root)
    head = worktree.get("HEAD", _UNBORN)
    holder = f"worktree {label} ({worktree.get('branch', 'detached').removeprefix('refs/heads/')}, uncommitted)"
    committed = set(own.names_at(head, ROOTS)) if head != _UNBORN else set()
    staged = set(filter(None, own.run("ls-files", "-z", "--", *ROOTS).split("\0")))
    names = sorted((staged | _on_disk(root)) - committed)
    out = [c for rel in names if (c := record_claim(rel, holder)) is not None]
    head_text, index_text = own.texts_at([f"{head}:{ROADMAP}", f":{ROADMAP}"])
    disk = root / ROADMAP
    before = {(c.ident, c.record) for c in row_claims(head_text or "", holder)}
    for text in (index_text or "", disk.read_text(encoding="utf-8") if disk.is_file() else ""):
        out += [c for c in row_claims(text, holder) if (c.ident, c.record) not in before]
    return sorted(set(out))


def _on_disk(root: Path) -> set[str]:
    return {p.relative_to(root).as_posix() for prefix in ROOTS for p in (root / prefix).rglob("*.md")}


def all_claims(git: Git) -> tuple[list[Claim], list[str]]:
    """Every claim, and a note for each worktree that couldn't be read (gone from disk, or bare)."""
    git = reading(git)
    claims = ref_claims(git)
    notes = []
    worktrees = git.worktrees()
    main_root = Path(worktrees[0]["worktree"]) if worktrees else git.root
    for wt in worktrees:
        path = Path(wt["worktree"])
        label = path.relative_to(main_root).as_posix() if path.is_relative_to(main_root) else str(path)
        if "bare" in wt or "prunable" in wt or not path.is_dir():
            notes.append(f"skipped worktree {label}: {'bare' if 'bare' in wt else 'not on disk'}")
            continue
        claims += worktree_claims(git, wt, label or ".")
    return sorted(set(claims)), notes


@dataclass(frozen=True)
class Holdings:
    """The claims of one series, read: who holds each id beyond main, which ids two records hold, and the next."""

    series: str
    claims: tuple[Claim, ...]

    def beyond_main(self) -> dict[str, list[Claim]]:
        on_main = {c.ident for c in self.claims if c.holder == MAIN}
        out: dict[str, list[Claim]] = defaultdict(list)
        for c in self.claims:
            if c.ident not in on_main:
                out[c.ident].append(c)
        return dict(out)

    def collisions(self) -> dict[str, list[Claim]]:
        """Ids two different records hold (two file names, or two roadmap titles), anywhere."""
        by_id: dict[str, list[Claim]] = defaultdict(list)
        for c in self.claims:
            by_id[c.ident].append(c)
        return {i: cs for i, cs in by_id.items() if len({c.record for c in cs}) > 1}

    def next_id(self) -> str:
        n = max((c.number for c in self.claims), default=0) + 1
        return str(n) if self.series == "lesson" else f"{self.series}{n}"


def holdings(claims: Iterable[Claim], series: str) -> Holdings:
    return Holdings(series, tuple(sorted(c for c in claims if c.series == series)))


def _holders(claims: list[Claim]) -> list[str]:
    """Each record an id's claims hold, with who holds it: ``origin/main`` alone where main holds it, since every
    branch carrying that record carries main's."""
    by_record: dict[str, list[str]] = defaultdict(list)
    for c in claims:
        by_record[c.record].append(c.holder)
    return [
        f"{record} ({MAIN if MAIN in holders else ', '.join(sorted(set(holders)))})"
        for record, holders in sorted(by_record.items())
    ]


def render(held: Holdings) -> list[str]:
    """The lines that report one series: its next free id first, then who holds each id beyond main, then each id
    two records hold."""
    lines = [f"{held.series}: next free {held.next_id()}"]
    beyond = held.beyond_main()
    for ident in sorted(beyond, key=lambda i: (beyond[i][0].number, i)):
        lines += [f"  held beyond {MAIN}: {ident}: {h}" for h in _holders(beyond[ident])]
    for ident, claims in sorted(held.collisions().items(), key=lambda kv: (kv[1][0].number, kv[0])):
        lines.append(f"  COLLISION {ident}: held by {len({c.record for c in claims})} records:")
        lines += [f"    {h}" for h in _holders(claims)]
    return lines
