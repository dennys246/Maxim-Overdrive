"""Seal the spec generator's test set: encrypt it into one archive and remove the plaintext (B95). The owner runs
this once, in their own terminal; no session runs it, since a session must never read the set.

    .venv/bin/python scripts/seal_set.py --recipient <age1se1... Secure Enclave key> --recipient <age1... recovery>

It refuses a shell with no terminal (a session's), recipients that aren't one Secure Enclave key and a recovery key,
and a tree that isn't ready: git's tree not clean, a file in the set that git ignores (``git rm`` would leave it in
the clear), the archive already there, or no committed sealed verdict baseline (``score_sealed.py --baseline``). It
then packs the set (``sealed_set.pack``), checks the tar reads back (``sealed_set.unpack``), pipes it into
``age`` for every recipient, writes the archive and its manifest beside it, and stages the plaintext's removal and the
two new files with git, for the owner to review and commit. It prints only file counts, digests and the recipients:
never a name inside the set, never its contents.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import subprocess
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path

import age_cli
import sealed_set
from records_git import Git
from spec_corpus import ROOT

BASELINE = ROOT / "tests" / "fixtures" / "imagination" / "sealed_verdicts.json"
MIN_RECIPIENTS = 2  # the owner's Secure Enclave key and the offline recovery identity (owner, 2026-12-30)
SECURE_ENCLAVE = "age1se1"  # age-plugin-se's recipients


def check_recipients(recipients: Sequence[str]) -> None:
    """The owner's command line seals to a Secure Enclave key and at least one other, the recovery identity; ``seal``
    itself takes any recipients, so the tests can seal to keys made in ``tmp_path``."""
    enclave = [r for r in recipients if r.startswith(SECURE_ENCLAVE)]
    if not enclave or len(enclave) == len(recipients):
        raise sealed_set.SealedSetError(
            f"give one {SECURE_ENCLAVE}... Secure Enclave recipient and the recovery identity's age1... recipient"
        )


def _refuse_unless_ready(git: Git, recipients: Sequence[str], env: Mapping[str, str]) -> None:
    root = git.root
    if len(recipients) < MIN_RECIPIENTS:
        raise sealed_set.SealedSetError(f"{len(recipients)} recipient(s): give the Secure Enclave key and the recovery")
    age_cli.version(env)
    if git.run("status", "--porcelain").strip():
        raise sealed_set.SealedSetError("the tree is not clean: commit or set aside every change first")
    tops = [p.relative_to(root).as_posix() for p in sealed_set.entries(root)]
    extra = git.run("status", "--porcelain", "--ignored", "--untracked-files=all", "--", *tops) if tops else ""
    if extra.strip():
        raise sealed_set.SealedSetError(
            f"{len(extra.splitlines())} untracked or ignored file(s) in the set: git would leave them in the clear"
        )
    if (root / sealed_set.ARCHIVE.relative_to(ROOT)).exists():
        raise sealed_set.SealedSetError("the archive exists already: the set is sealed")
    if not (root / BASELINE.relative_to(ROOT)).is_file():
        raise sealed_set.SealedSetError("no sealed verdict baseline: run score_sealed.py --baseline and commit first")


def seal(root: Path, recipients: Sequence[str], *, env: Mapping[str, str]) -> sealed_set.Manifest:
    """Encrypt the set under ``root`` to ``recipients``, write the archive and manifest, and stage the change; the
    manifest's contents, which are all this reports."""
    git = Git(root, env)
    _refuse_unless_ready(git, recipients, env)
    paths = sealed_set.files(root)
    if not paths:
        raise sealed_set.SealedSetError("the sealed set has no files under this tree")
    tar = sealed_set.pack(paths, root)
    sealed_set.unpack(tar)  # refused now, with the plaintext still here, rather than at every score after
    data = age_cli.encrypt(tar, recipients, env=env)
    archive, manifest = (root / p.relative_to(ROOT) for p in (sealed_set.ARCHIVE, sealed_set.MANIFEST))
    archive.parent.mkdir(parents=True, exist_ok=True)
    archive.write_bytes(data)
    rels = [p.relative_to(root).as_posix() for p in paths]
    digests = (hashlib.sha256(tar).hexdigest(), hashlib.sha256(data).hexdigest())
    sealed_set.write_manifest(manifest, sealed_set.Manifest(*digests, sealed_set.counts(rels)))
    _stage(git, [p.relative_to(root).as_posix() for p in sealed_set.entries(root)], [archive, manifest])
    return sealed_set.read_manifest(manifest)


def _stage(git: Git, tops: Sequence[str], written: Sequence[Path]) -> None:
    """Stage the plaintext's removal and the new files. If git refuses, the tree is put back as it was (the new
    files deleted, the plaintext restored from ``HEAD``, which the clean-tree check made current), and the refusal
    gives git's exit status alone: its stderr would name files of the set."""
    removed = False
    try:
        git.run("rm", "-r", "-q", "--", *tops)
        removed = True
        git.run("add", "--", *(p.relative_to(git.root).as_posix() for p in written))
    except subprocess.CalledProcessError as exc:
        for path in written:
            path.unlink(missing_ok=True)
        if removed:
            _restore(git, tops, exc)
        raise sealed_set.SealedSetError(
            f"git {exc.cmd[1]} exited {exc.returncode}; nothing is sealed and the tree is as it was"
        ) from exc


def _restore(git: Git, tops: Sequence[str], cause: subprocess.CalledProcessError) -> None:
    """Put the set's plaintext back from ``HEAD`` after a failed staging; if git refuses that too, say the tree is
    half-staged and how to finish by hand."""
    try:
        git.run("restore", "--staged", "--worktree", "--source=HEAD", "--", *tops)
    except subprocess.CalledProcessError as again:
        raise sealed_set.SealedSetError(
            f"git {cause.cmd[1]} exited {cause.returncode}, then git restore exited {again.returncode}: the set's "
            "removal may be half-staged; run `git restore --staged --worktree --source=HEAD` on the set by hand and "
            "check `git status`"
        ) from again


def main(argv: Sequence[str] | None = None, env: Mapping[str, str] | None = None, root: Path = ROOT) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--recipient", action="append", default=[], help="an age recipient; give both keys")
    args = parser.parse_args(argv)
    env = {k: v for k, v in (os.environ if env is None else env).items() if not k.startswith("GIT_")}
    try:
        sealed_set.refuse_unless_a_terminal(sys.stdin)
        check_recipients(args.recipient)
        report = seal(root, args.recipient, env=env)
    except (sealed_set.SealedSetError, age_cli.AgeError) as exc:
        print(f"seal_set: refused: {exc}", file=sys.stderr)
        return 1
    except subprocess.CalledProcessError as exc:  # git in a readiness check; its stderr may name the set's files
        print(f"seal_set: refused: git {exc.cmd[1]} exited {exc.returncode}", file=sys.stderr)
        return 1
    print(f"seal_set: sealed {sum(report.files.values())} files")
    print(f"  tar sha256: {report.tar_sha256}\n  archive sha256: {report.archive_sha256}\n  files: {report.files}")
    print(f"  recipients: {', '.join(args.recipient)}")
    print("Review `git status`, then commit the staged change.")
    return 0


if __name__ == "__main__":  # pragma: no cover - the owner's command line; main is tested directly
    raise SystemExit(main())
