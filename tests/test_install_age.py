"""The pinned age's installer (``ci/install_age.sh``, B95) and where CI runs it, as ``tests/test_chrome.py`` holds
Chrome's: the platform it picks, its refusals, and every job that runs the gate installing it first. No test downloads:
a stand-in curl copies a tarball built here."""

from __future__ import annotations

import hashlib
import io
import os
import re
import subprocess
import tarfile
from pathlib import Path
from typing import Any

import pytest
import yaml

from tests._records import _load

age_cli = _load("age_cli")

ROOT = Path(__file__).resolve().parents[1]
INSTALLER = ROOT / "ci" / "install_age.sh"
PINNED = age_cli.pinned_version()


def _detected(tmp_path: Path, system: str, machine: str) -> subprocess.CompletedProcess[str]:
    """What ci/install_age.sh picks on a machine whose uname says ``system``/``machine`` (a stand-in uname)."""
    fake = tmp_path / "bin"
    fake.mkdir(exist_ok=True)
    uname = fake / "uname"
    uname.write_text(f'#!/bin/sh\ncase "$1" in -s) echo {system} ;; -m) echo {machine} ;; esac\n')
    uname.chmod(0o755)
    env = {"PATH": f"{fake}{os.pathsep}/usr/bin{os.pathsep}/bin"}
    return subprocess.run(["bash", str(INSTALLER), "--platform"], env=env, capture_output=True, text=True, check=False)


@pytest.mark.parametrize(
    ("system", "machine", "platform"), [("Linux", "x86_64", "linux-x86_64"), ("Darwin", "arm64", "macos-arm64")]
)
def test_the_age_installer_picks_the_build_for_this_machine(
    tmp_path: Path, system: str, machine: str, platform: str
) -> None:
    done = _detected(tmp_path, system, machine)
    assert (done.returncode, done.stdout) == (0, f"{platform}\n")


@pytest.mark.parametrize(("system", "machine"), [("Darwin", "x86_64"), ("Linux", "aarch64")])
def test_the_age_installer_refuses_a_machine_with_no_pinned_build(tmp_path: Path, system: str, machine: str) -> None:
    done = _detected(tmp_path, system, machine)
    assert done.returncode != 0
    assert f"no pinned age build for {system}/{machine}" in done.stderr


def test_every_job_that_runs_the_gate_installs_the_pinned_age_first() -> None:
    for workflow, job in (("test.yml", "prepush"), ("drift.yml", "drift"), ("nightly.yml", "nightly")):
        steps = yaml.safe_load((ROOT / ".github" / "workflows" / workflow).read_text())["jobs"][job]["steps"]
        names = [s.get("name") for s in steps]
        assert names.index("Install age") < names.index("Gate"), workflow
        install = steps[names.index("Install age")]["run"]
        assert install == 'age="$(ci/install_age.sh "$RUNNER_TEMP/age")" && echo "AGE=$age" >> "$GITHUB_ENV"'


def _install(tmp_path: Path, *, digest_ok: bool = True, said: str = PINNED, fetched: bool = True) -> tuple[Any, Path]:
    """ci/install_age.sh, copied beside a pin file for a tarball built here, run with a stand-in curl that copies that
    tarball (or fails): the installer's own refusals, with no download."""
    ci, tarball, dest = tmp_path / "ci", tmp_path / "age.tar.gz", tmp_path / "dest"
    ci.mkdir()
    script = f"#!/bin/sh\necho '{said}'\n".encode()
    with tarfile.open(tarball, "w:gz") as tar:
        info = tarfile.TarInfo("age/age")
        info.size, info.mode = len(script), 0o755  # executable, as the release's tarball holds it
        tar.addfile(info, io.BytesIO(script))
    digest = hashlib.sha256(tarball.read_bytes()).hexdigest() if digest_ok else "0" * 64
    pins = (INSTALLER.parent / "age.env").read_text(encoding="utf-8")
    (ci / "age.env").write_text(re.sub(r"AGE_MACOS_ARM64_SHA256=\S+", f"AGE_MACOS_ARM64_SHA256={digest}", pins))
    (ci / "install_age.sh").write_text(INSTALLER.read_text(encoding="utf-8"), encoding="utf-8")
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    curl = bin_dir / "curl"  # takes "-o <file>" and copies the tarball there, or fails as a refused download does
    copy = f'cp "{tarball}" "$2"' if fetched else "echo partial > \"$2\"; echo 'curl: (22) 404' >&2; exit 22"
    curl.write_text(f'#!/bin/sh\nwhile [ "$1" != -o ]; do shift; done; {copy}\n')
    curl.chmod(0o755)
    env = {"PATH": f"{bin_dir}{os.pathsep}/usr/bin{os.pathsep}/bin"}
    argv = ["bash", str(ci / "install_age.sh"), str(dest), "macos-arm64"]
    return subprocess.run(argv, env=env, capture_output=True, text=True, check=False), dest


def test_the_age_installer_installs_the_pinned_tarball_and_prints_its_binary(tmp_path: Path) -> None:
    done, dest = _install(tmp_path)
    assert (done.returncode, done.stdout) == (0, f"{dest}/age/age\n"), done.stderr
    assert not list(dest.glob("*.tar.gz"))  # the tarball is removed once unpacked


@pytest.mark.parametrize(
    ("kwargs", "match"),
    [
        ({"digest_ok": False}, "the download's SHA-256 is not the pinned 0000"),
        ({"said": "v1.0.0"}, f"installed age reports 'v1.0.0', not {PINNED}"),
        ({"fetched": False}, "curl: (22) 404"),
    ],
)
def test_the_age_installer_refuses_a_download_that_isnt_the_pin(
    tmp_path: Path, kwargs: dict[str, Any], match: str
) -> None:
    done, dest = _install(tmp_path, **kwargs)
    assert done.returncode != 0
    assert match in done.stderr
    assert done.stdout == ""  # no binary path for a caller to take
    assert not list(dest.glob("*.tar.gz"))  # a refused tarball is never left to unpack
