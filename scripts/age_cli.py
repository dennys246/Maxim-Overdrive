"""The ``age`` command line (age-encryption.org/v1): how the sealed set is encrypted and decrypted (B95).

``age`` is the binary ``$AGE`` names, else the pinned build's default install under ``$HOME`` (``ci/age.env``,
``ci/install_age.sh``; the remote gate passes ``HOME`` but not ``AGE``), else the first ``age`` on the caller's
``PATH``, and it must report the pinned version, as Chrome must (``scripts/chrome.py``). The owner's identity is a
Secure Enclave key (``age-plugin-se``, which ``age`` finds on ``PATH`` and which asks for Touch ID at each
decryption), so no session can decrypt; the recovery identity is kept offline behind a passphrase.
``docs/agents_reference.md`` ("The sealed set's key") says how the keys are made and kept. Plaintext goes in and comes
out through pipes, never a file.
"""

from __future__ import annotations

import re
import shutil
import subprocess
from collections.abc import Mapping, Sequence
from pathlib import Path

PINS = Path(__file__).resolve().parents[1] / "ci" / "age.env"


class AgeError(Exception):
    """``age`` is missing, the wrong version, or failed; the message carries its exit status and its stderr, which
    names keys and files, never plaintext."""


def pinned_version(pins: Path = PINS) -> str:
    """``AGE_VERSION`` from the pin file, whose lines are ``KEY=value``, comments or blank; refused otherwise."""
    found: dict[str, str] = {}
    for n, line in enumerate(pins.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        m = re.fullmatch(r"([A-Z0-9_]+)=(\S+)", line)
        if m is None:
            raise AgeError(f"{pins.name} line {n} isn't KEY=value")
        found[m[1]] = m[2]
    if "AGE_VERSION" not in found:
        raise AgeError(f"{pins.name} names no AGE_VERSION")
    return found["AGE_VERSION"]


def default_binary(home: Path, pins: Path = PINS) -> Path:
    """Where ``ci/install_age.sh "$HOME/.cache/maxim-overdrive/age/<AGE_VERSION>"`` puts the pinned age."""
    return home / ".cache" / "maxim-overdrive" / "age" / pinned_version(pins) / "age" / "age"


def binary(env: Mapping[str, str]) -> Path:
    """``$AGE``, else the default install under ``$HOME`` if it is there, else ``age`` on ``env``'s ``PATH``; refused
    if none is a file."""
    default = default_binary(Path(env["HOME"])) if env.get("HOME") else None
    found = env.get("AGE") or (
        str(default) if default and default.is_file() else shutil.which("age", path=env.get("PATH", ""))
    )
    if not found or not Path(found).is_file():
        raise AgeError(
            'no age binary: run ci/install_age.sh "$HOME/.cache/maxim-overdrive/age/<AGE_VERSION>", or set AGE'
        )
    return Path(found)


def _run(args: Sequence[str], data: bytes, env: Mapping[str, str]) -> bytes:
    """``age`` with ``args``, ``data`` on stdin and the caller's environment; its stdout, or `AgeError`."""
    done = subprocess.run([str(binary(env)), *args], input=data, capture_output=True, env=dict(env), check=False)
    if done.returncode != 0:
        raise AgeError(f"age {args[0]} exited {done.returncode}: {done.stderr.decode('utf-8', 'replace').strip()}")
    return done.stdout


def version(env: Mapping[str, str], pins: Path = PINS) -> str:
    """``age --version``, refused unless it is the pinned build's."""
    text = _run(["--version"], b"", env).decode("utf-8", "replace").strip()
    want = pinned_version(pins)
    if text != want:
        raise AgeError(f"age reports {text!r}, not the pinned {want!r} (ci/age.env)")
    return text


def encrypt(data: bytes, recipients: Sequence[str], *, env: Mapping[str, str]) -> bytes:
    """``data`` encrypted to every recipient (``age1...``, or a plugin's ``age1se1...``), as binary age."""
    if not recipients:
        raise AgeError("no recipients: the archive would be unreadable")
    return _run([arg for r in recipients for arg in ("-r", r)], data, env)


def decrypt(archive: Path, identity: Path, *, env: Mapping[str, str]) -> bytes:
    """``archive`` decrypted with ``identity``, into memory, by the pinned age."""
    version(env)
    return _run(["-d", "-i", str(identity), str(archive)], b"", env)
