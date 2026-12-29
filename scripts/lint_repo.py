"""What the standards lint reads from git: the tracked text files, and the base branch's pyproject.toml."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path


def _git_env() -> dict[str, str]:
    """The gate's own environment, on purpose: these git calls read the repository the gate is run in."""
    return dict(os.environ)


def repository_names(root: Path, *, ignored: bool = False) -> list[str]:
    """Every file git sees, tracked or untracked and not ignored, whatever it holds: a name check reads these, since
    ``tracked_text_files`` drops a file that isn't UTF-8 or a link to nothing (agents_md Trust SF3). With ``ignored``,
    the ignored names too, a wholly ignored folder as its own name ending in ``/``: an ignore file, the repository's
    or the user's own, hides a file from git, not from a tool that loads it (agents_md delta 1, Trust F1)."""
    # -z: unquoted names. Without it git quotes a non-ASCII name ("\303\251.md"), no such file exists, and every check
    # skips the file without a word (home_paths review F3).
    lists = [["-co", "--exclude-standard"]] + ([["-oi", "--exclude-standard", "--directory"]] if ignored else [])
    names: list[str] = []
    for args in lists:
        cmd = ["git", "ls-files", "-z", *args]
        out = subprocess.run(cmd, cwd=root, env=_git_env(), capture_output=True, text=True, check=True)
        names += filter(None, out.stdout.split("\0"))
    return names


def tracked_text_files(root: Path) -> dict[str, str]:
    files = {}
    for rel in repository_names(root):
        p = root / rel
        if p.is_file():
            try:
                files[rel] = p.read_text(encoding="utf-8")
            except UnicodeDecodeError:  # binary, or text that isn't UTF-8 (B45): no markers to find
                continue
    return files


def base_pyproject(root: Path, base: str | None) -> tuple[str | None, list[str]]:
    """The base's pyproject.toml, or None when there is no base or the base has no pyproject. An unknown ref is a
    finding, not a skip: a typo must not quietly switch the ratchet off."""
    if base is None:
        return None, []
    verify = ["git", "rev-parse", "--verify", "-q", f"{base}^{{commit}}"]
    known = subprocess.run(verify, cwd=root, env=_git_env(), capture_output=True, check=False)
    if known.returncode != 0:
        return None, [f"--base {base} is not a commit in this repository, so the coverage and size ratchets can't run"]
    show = ["git", "show", f"{base}:pyproject.toml"]
    out = subprocess.run(show, cwd=root, env=_git_env(), capture_output=True, text=True, check=False)
    return (out.stdout if out.returncode == 0 else None), []
