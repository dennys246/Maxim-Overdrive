"""The ``records.py`` commands: ``index`` and ``renumber`` (records_layout §5, §6), and ``claimed`` and ``next-id``.

``index`` and ``renumber`` read the working tree and write into it; neither commits. ``claimed`` and ``next-id``
only read: who holds each id on main, on every branch main doesn't contain and in every worktree
(``records_claims``). The base is the merge base with a freshly fetched
``origin/main`` (RL12), and ``renumber`` refuses to run during an uncommitted merge.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path

from lint_records import HAND_EDIT
from records import load_records
from records_claims import all_claims, holdings, render
from records_git import Git
from records_index import edit_found, generate, generation, headers_of
from records_renumber import RenumberError, merged_commit, merged_own, parse_mapping, plan
from records_tree import ROOTS, tree_files, write


def known_generations(git: Git) -> list[dict[str, str]]:
    """What HEAD's, the base's and (during a merge) MERGE_HEAD's records generate: the text a generated file may
    hold without being a hand edit. The base is the merge base with ``origin/main`` as last fetched."""
    revs = ["HEAD"] if git.ok("rev-parse", "-q", "--verify", "HEAD") else []
    if revs and git.ok("rev-parse", "-q", "--verify", "origin/main"):
        revs.append(git.merge_base("origin/main"))
    revs += ["MERGE_HEAD"] if git.merging() else []
    return [generation(git.files_at(rev, ROOTS)) for rev in revs]


def index(root: Path, git: Git) -> int:
    """Regenerate every generated file from the records; refuse, writing nothing, when a generated file was edited
    other than by ``index`` (``records_index.edit_found``)."""
    files = tree_files(root)
    records, problems = load_records(files)
    out, missing = generate(records, headers_of(files))
    current = {p: (root / p).read_text(encoding="utf-8") for p in out if (root / p).is_file()}
    known = [out, *known_generations(git)]
    merging = git.merging()
    for path in sorted(current):
        if (edit := edit_found(path, current[path], known, merging=merging)) is not None:
            problems.append(f"{path} {edit}: {HAND_EDIT}")
    problems += missing
    if problems:
        for p in problems:
            print(f"records index: {p}", file=sys.stderr)
        print("records index: nothing was written", file=sys.stderr)
        return 1
    write(root, {p: t for p, t in out.items() if current.get(p) != t})
    print(f"records index: {len(out)} generated file(s), {len(records)} record(s)")
    return 0


def renumber(root: Path, git: Git, pairs: list[str], merged: str | None) -> int:
    if git.merging():
        print("records renumber: refused during an uncommitted merge; commit the merge first (RL12)", file=sys.stderr)
        return 1
    try:
        mapping = parse_mapping(pairs)
        files = {**git_tracked(git), **tree_files(root)}
        if merged:
            merge = merged_commit(git, merged)
            added, own = merged_own(git, merge, mapping)
            base_paths = {r.path for r in load_records(files)[0]} - added  # only that merge's records are its own
            writes, report = plan(files, base_paths, {}, mapping, own=own)
        else:
            base = git.fetch_base()
            base_paths = set(git.files_at(base, ROOTS))
            writes, report = plan(files, base_paths, git.hunks(base), mapping)
    except RenumberError as exc:
        print(f"records renumber: {exc}", file=sys.stderr)
        return 1
    except subprocess.CalledProcessError as exc:  # a fetch with no network, say: reported, nothing written
        print(f"records renumber: {git_failure(exc)}", file=sys.stderr)
        return 1
    write(root, writes)
    for old, new in report.renamed:
        print(f"renamed {old} -> {new}")
    print(f"rewrote {len(report.rewritten)} citation line(s) the branch added or changed")
    for line in report.listed:
        print(f"not rewritten (main's, or a hand-resolved line): {line}")
    print("a green check doesn't prove a listed citation moved: read each one")
    return index(root, git)


def claimed(git: Git, series: list[str], *, fetch: bool) -> int:
    """Report each series (every one when none is named): its next free id, who holds each id beyond main, and each
    id two records hold. A series no record holds is refused, so a misspelt one never starts a new count at 1."""
    if fetch:
        git.run("fetch", "-q", "origin")
    claims, notes = all_claims(git)
    known = sorted({c.series for c in claims})
    if unknown := [s for s in series if s not in known]:
        known_list = ", ".join(known)
        print(f"records: no record holds series {', '.join(unknown)}; the series are {known_list}", file=sys.stderr)
        return 1
    origin = "fetched now" if fetch else "as last fetched; --fetch fetches origin first"
    print(f"records: origin/main, the branches it doesn't contain ({origin}) and every worktree's uncommitted records")
    for note in notes:
        print(f"records: {note}")
    for name in series or known:
        print("\n".join(render(holdings(claims, name))))
    return 0


def git_tracked(git: Git) -> dict[str, str]:
    """Every tracked or untracked (not ignored) text file in the working tree, as the citations' rewrite reads
    them: an uncommitted file's citations are the branch's own lines too."""
    out = {}
    for rel in filter(None, git.run("ls-files", "-z", "-co", "--exclude-standard").split("\0")):
        path = git.root / rel
        if path.is_file():
            try:
                out[rel] = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:  # binary: no citations to rewrite
                continue
    return out


def git_failure(exc: subprocess.CalledProcessError) -> str:
    stderr = exc.stderr.decode("utf-8", "replace") if isinstance(exc.stderr, bytes) else str(exc.stderr or "")
    return f"git {' '.join(map(str, exc.cmd[1:3]))} failed: {stderr.strip()}"


def main(argv: list[str], *, cwd: Path, env: Mapping[str, str]) -> int:
    """Run one command; a git failure (``cwd`` outside a repository, no merge base with ``origin/main``) is a
    refusal that names git's error, never a traceback (delta N2)."""
    try:
        return _dispatch(argv, cwd=cwd, env=env)
    except subprocess.CalledProcessError as exc:
        print(f"records: {git_failure(exc)}", file=sys.stderr)
        return 1


def _dispatch(argv: list[str], *, cwd: Path, env: Mapping[str, str]) -> int:
    """Run one command on the repository the caller is in (``cwd``'s top level), never the one this script lives
    in. Git runs with ``env``, the command's own."""
    parser = argparse.ArgumentParser(prog="records.py", description="the shared records' commands")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("index", help="regenerate every generated file from the records")
    p = sub.add_parser("renumber", help="move this branch's records off colliding ids")
    p.add_argument("pairs", nargs="+", metavar="OLD=NEW")
    p.add_argument("--merged", metavar="PR", help="rename the record PR's merge added (a duplicate on main)")
    commands = (("claimed", "*", "who holds each id"), ("next-id", None, "the next free id, and who holds"))
    for name, many, text in commands:
        p = sub.add_parser(name, help=f"{text}: main, every branch main doesn't contain, every worktree (reads only)")
        p.add_argument("series", nargs=many, help="lesson, B, a decision prefix (O) or a roadmap prefix (OD-C)")
        p.add_argument("--fetch", action="store_true", help="fetch origin first (otherwise as last fetched)")
    args = parser.parse_args(argv)
    root = Path(Git(cwd, env).run("rev-parse", "--show-toplevel").strip())
    git = Git(root, env)
    if args.command == "index":
        return index(root, git)
    if args.command in ("claimed", "next-id"):
        return claimed(git, [args.series] if isinstance(args.series, str) else args.series, fetch=args.fetch)
    return renumber(root, git, args.pairs, args.merged)
