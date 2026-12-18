"""The ``records.py`` commands: ``index`` and ``renumber`` (records_layout §5, §6), and ``claimed`` and ``next-id``.

``index`` and ``renumber`` read the working tree and write into it; neither commits. ``claimed`` and ``next-id``
write only what fetching ``origin`` writes (nothing under ``--no-fetch``), and read who holds each id on main, on every
branch main doesn't contain and in every worktree (``records_claims``). The base is the merge base with a freshly
fetched ``origin/main`` (RL12), and ``renumber`` refuses to run during an uncommitted merge.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path

from lint_records import HAND_EDIT
from records import load_records
from records_claims import MAIN, all_claims, holdings, reading, render, render_dates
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


def claimed(git: Git, counters: list[str], *, fetch: bool, bare_id: bool) -> int:
    """Report each counter (every one when none is named): its next free id, who holds each id beyond main, and each
    id two lanes hold; exit 1 when one is. With ``bare_id`` (``next-id``) the report goes to stderr and the id alone to
    stdout, so ``id=$(records.py next-id O)`` works, and it exits 1 too when its counter has a collision. It fetches
    ``origin`` first unless ``fetch`` is off (``--no-fetch``, O200), and a failed fetch exits 1 rather than answer from
    stale refs. A counter no record holds is refused, so a misspelt one never starts a new count at 1. Every git call,
    the fetch and the header included, reads the repository the scan reads (``reading``)."""
    git = reading(git)
    if fetch:
        try:
            git.run("fetch", "-q", "origin")
        except subprocess.CalledProcessError as exc:  # no network, say: refused, never a stale answer passed as fresh
            print(
                f"records: {git_failure(exc)}; rerun once the fetch can succeed"
                " (--no-fetch reads origin as last fetched, blind to what was pushed since)",
                file=sys.stderr,
            )
            return 1
    survey = all_claims(git)
    known = sorted({c.counter for c in survey.claims})
    if unknown := [c for c in counters if c not in known]:
        known_list = ", ".join(known)
        print(f"records: no record holds counter {', '.join(unknown)}; the counters are {known_list}", file=sys.stderr)
        return 1
    report = sys.stderr if bare_id else sys.stdout
    for line in [*_claim_header(git, fetched=fetch), *(f"records: {n}" for n in survey.notes)]:
        print(line, file=report)
    held = [holdings(survey.claims, c) for c in counters or known]
    for line in [*(line for h in held for line in render(h)), *render_dates(held, survey.dates)]:
        print(line, file=report)
    if bare_id:
        print(held[0].next_id())
    return 1 if any(h.collisions() for h in held) else 0


def _claim_header(git: Git, *, fetched: bool) -> list[str]:
    tip = git.run("log", "-1", "--no-show-signature", "--format=%h of %cs", MAIN, check=False).strip() or "absent"
    when = "fetched now" if fetched else "as last fetched: --no-fetch"
    return [
        f"records: {MAIN} ({tip}, {when}); its branches and every local branch and worktree on this machine; another"
        " machine's branches only once pushed and fetched",
        "records: nothing reserves an id: write the record right after, and renumber what still collides (§5)",
    ]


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
    commands = (
        ("claimed", "*", "who holds each id"),
        ("next-id", None, "the next free id alone on stdout; who holds each on stderr"),
    )
    for name, many, text in commands:
        p = sub.add_parser(
            name, help=f"{text}: main, every branch main doesn't contain, every worktree (fetches, then reads)"
        )
        p.add_argument("counter", nargs=many, help="lesson, B, a decision prefix (O) or a roadmap prefix (OD-C)")
        p.add_argument(
            "--no-fetch", action="store_true", help="read origin as last fetched (by default it is fetched first)"
        )
    args = parser.parse_args(argv)
    # the claims read the repository cwd is in, whatever GIT_DIR says: under GIT_DIR, git calls cwd the top level
    finder = reading(Git(cwd, env)) if args.command in ("claimed", "next-id") else Git(cwd, env)
    root = Path(finder.run("rev-parse", "--show-toplevel").strip())
    git = Git(root, env)
    if args.command == "index":
        return index(root, git)
    if args.command in ("claimed", "next-id"):
        bare_id = args.command == "next-id"
        return claimed(git, [args.counter] if bare_id else args.counter, fetch=not args.no_fetch, bare_id=bare_id)
    return renumber(root, git, args.pairs, args.merged)
