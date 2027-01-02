"""The spec generator's sealed test set as one archive (AGENTS.md "Sealed sets stay unread", B95).

The set is stage 1b's test labels (``labels/test/``) and test runs (each top-level entry of ``runs/`` named ``test*``).
``pack`` makes one tar of them, the same bytes for the same files on any machine (sorted names, no times, owners or
modes), and ``unpack`` reads one back into memory as `Member`s, which ``records.read_run`` reads as it reads a file.
Nothing here encrypts (``age_cli``) or judges (``spec_corpus``); ``seal_set.py`` and ``score_sealed.py``, which the
owner runs, are its only callers outside the tests.

Encrypting stops an accidental read, by an agent or an ordinary gate run, and nothing more: the repository is public
and git history keeps the plaintext.
"""

from __future__ import annotations

import io
import json
import tarfile
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import TextIO

from spec_corpus import ROOT, SEALED_PREFIX, STAGE1B_RUNS

SPIKE = STAGE1B_RUNS.parent
LABELS = SPIKE / "labels" / "test"
ARCHIVE = SPIKE / "sealed" / "test.tar.age"
MANIFEST = SPIKE / "sealed" / "manifest.json"
MANIFEST_VERSION = 1


class SealedSetError(Exception):
    """The sealed set or its archive is not as this module requires; the message names no file's contents."""


def refuse_unless_a_terminal(stdin: TextIO | None) -> None:
    """Refused unless ``stdin`` is a terminal: the owner runs the two commands that read the set in their own, and a
    session's shell has none (AGENTS.md "Sealed sets stay unread"). It stops an accident, as the hook does, not a
    session set on faking one."""
    if stdin is None or not stdin.isatty():  # None: started with stdin closed
        raise SealedSetError("not a terminal: only the owner runs this, in their own terminal")


@dataclass(frozen=True)
class Member:
    """One file of the archive, held in memory: its path from the repository root and its text. ``name`` and
    ``read_text`` are what ``records.read_run`` and ``strict.read_jsonl`` read of a ``Path``."""

    rel: str
    text: str = field(repr=False)  # a repr, or a message that formats a member, names it by path alone

    def __str__(self) -> str:
        return self.rel

    @property
    def name(self) -> str:
        return PurePosixPath(self.rel).name

    def read_text(self, encoding: str = "utf-8") -> str:
        if encoding != "utf-8":
            raise SealedSetError(f"{self.name}: members are UTF-8, not {encoding}")
        return self.text


def entries(root: Path = ROOT) -> list[Path]:
    """The sealed set's top-level paths under ``root``: ``labels/test`` and each ``runs/test*``, whichever exist."""
    spike = root / SPIKE.relative_to(ROOT)
    runs = spike / "runs"
    labels = [spike / LABELS.relative_to(SPIKE)] if (spike / LABELS.relative_to(SPIKE)).exists() else []
    found = sorted(p for p in runs.iterdir() if p.name.startswith(SEALED_PREFIX)) if runs.is_dir() else []
    return labels + found


def files(root: Path = ROOT) -> list[Path]:
    """Every regular file of the sealed set under ``root``, sorted by its path from ``root``; a link is refused."""
    out: list[Path] = []
    for entry in entries(root):
        for path in [entry, *entry.rglob("*")] if entry.is_dir() else [entry]:
            if path.is_symlink():
                raise SealedSetError(f"a link in the sealed set ({path.relative_to(root).as_posix()}) is not archived")
            if path.is_file():
                out.append(path)
    return sorted(out, key=lambda p: p.relative_to(root).as_posix())


def pack(paths: Sequence[Path], root: Path = ROOT) -> bytes:
    """One uncompressed POSIX tar of ``paths``, named from ``root``, in sorted order, every time, owner and mode
    fixed, so the same files give the same bytes."""
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w", format=tarfile.PAX_FORMAT) as tar:
        for path in sorted(paths, key=lambda p: p.relative_to(root).as_posix()):
            data = path.read_bytes()
            info = tarfile.TarInfo(path.relative_to(root).as_posix())
            info.size, info.mtime, info.mode, info.uid, info.gid = len(data), 0, 0o644, 0, 0
            tar.addfile(info, io.BytesIO(data))
    return buffer.getvalue()


def unpack(data: bytes) -> list[Member]:
    """The archive's files as `Member`s, in archive order. A member that isn't a regular file, a name that is
    absolute, climbs out (``..``) or repeats, or text that isn't UTF-8 is refused."""
    try:
        return _members(data)
    except tarfile.TarError as exc:
        raise SealedSetError(f"the archive is not a tar ({type(exc).__name__})") from exc


def _members(data: bytes) -> list[Member]:
    members: list[Member] = []
    seen: set[str] = set()
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:") as tar:
        for info in tar:
            name = PurePosixPath(info.name)
            if not info.isfile() or name.is_absolute() or ".." in name.parts or info.name in seen:
                raise SealedSetError(f"archive member {len(members) + 1} is not a plain, relative, new file")
            seen.add(info.name)
            stream = tar.extractfile(info)
            assert stream is not None  # a regular file always has one
            try:
                members.append(Member(info.name, stream.read().decode("utf-8")))
            except UnicodeDecodeError as exc:
                raise SealedSetError(f"archive member {len(members) + 1} is not UTF-8") from exc
    return members


def counts(rels: Sequence[str]) -> dict[str, int]:
    """How many files each top-level entry of the set holds, by its path from the repository root: all a report
    may say about the set's contents."""
    out: dict[str, int] = {}
    for rel in rels:
        parts = PurePosixPath(rel).parts
        top = "/".join(parts[:4])  # spikes/specgen1b/<labels|runs>/<entry>
        out[top] = out.get(top, 0) + 1
    return dict(sorted(out.items()))


@dataclass(frozen=True)
class Manifest:
    """What the archive's manifest records: the tar's digest, the encrypted archive's and the file count per entry."""

    tar_sha256: str
    archive_sha256: str
    files: dict[str, int]


def write_manifest(path: Path, manifest: Manifest) -> None:
    body = {"version": MANIFEST_VERSION, "tar_sha256": manifest.tar_sha256,
            "archive_sha256": manifest.archive_sha256, "files": manifest.files}  # fmt: skip
    path.write_text(json.dumps(body, indent=1) + "\n", encoding="utf-8")


def read_manifest(path: Path) -> Manifest:
    """The archive's manifest, refused at an unknown version, with keys other than its format's, or with a value of
    the wrong kind."""
    if not path.is_file():
        raise SealedSetError(f"no {path.name}: the set is not sealed in this tree")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SealedSetError(f"{path.name}: not JSON (line {exc.lineno})") from exc
    if not isinstance(data, dict) or data.get("version") != MANIFEST_VERSION:
        raise SealedSetError(f"{path.name}: not a version {MANIFEST_VERSION} manifest")
    if set(data) != {"version", "tar_sha256", "archive_sha256", "files"}:
        raise SealedSetError(f"{path.name}: keys {sorted(data)} are not the manifest's")
    files = data["files"]
    digests = (data["tar_sha256"], data["archive_sha256"])
    if not all(isinstance(d, str) for d in digests) or not (
        isinstance(files, dict) and all(isinstance(k, str) and type(v) is int for k, v in files.items())
    ):
        raise SealedSetError(f"{path.name}: a digest is not text, or a count is not a whole number")
    return Manifest(data["tar_sha256"], data["archive_sha256"], files)
