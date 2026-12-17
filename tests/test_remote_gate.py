"""scripts/remote_gate.py: gate branches on another machine, against a fake remote under tmp_path (no network).

The fake remote is strict where the real one is: ``ssh`` runs the command under zsh (the mini's login shell; ``sh``
where there is none) with an emptied environment and ``PATH=<shims>:/usr/bin:/bin`` (``shims`` is empty unless a test
plants a command there, to make a race happen at one exact step), plus a planted ``GIT_DIR`` and
``MAXIM_OVERDRIVE_UNLOCKED`` the script must not let through; ``scp`` never makes directories; both insist on ``--``
before the host. The "origin" is a local repository whose ``scripts/prepush.sh`` is a stub, so the tests check what
the script does around the gate (bundling, refs, worktrees, venvs, masks, the PASS line, refusals), not the gate.
"""

from __future__ import annotations

import getpass
import importlib.util
import os
import re
import shutil
import stat
import sys
from pathlib import Path

import pytest

from tests._gitutil import git

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("remote_gate", ROOT / "scripts" / "remote_gate.py")
assert _spec is not None
assert _spec.loader is not None
rg = importlib.util.module_from_spec(_spec)
sys.modules["remote_gate"] = rg
_spec.loader.exec_module(rg)

HOST = "secret-host.invalid"  # stands for the private host: it must reach no file and no output
ALIAS = "gate-box"  # an ssh config alias whose HostName is HOST
RESOLVE = f'if [ "$1" = -G ]; then printf "hostname %s\\nuser remote-user\\nport 22\\n" "{HOST}"; exit 0; fi\n'
BRANCH = "phase1/x-y"
WT = "phase1+x-y"
LEAK_CHECK = 'if [ -n "${GIT_DIR:-}${MAXIM_OVERDRIVE_UNLOCKED:-}" ]; then echo "leaked into the gate"; exit 5; fi\n'
PASSING = (
    "#!/bin/bash\n" + LEAK_CHECK + 'echo "godot=$GODOT workers=${PYTEST_XDIST_AUTO_NUM_WORKERS:-auto}"\n'
    'echo "on stderr" >&2\n'
    "printf '\\nprepush: PASS %s (base %s)%s\\n' \"$(git rev-parse --short=12 HEAD)\" stub ''\n"
)
FAILING = (
    '#!/bin/bash\necho "godot=$GODOT tmp=$TMPDIR_SEEN"\necho "ran as $(id -un), alone"\n'
    'echo "FAILED tests/test_x.py::test_y"\nexit 3\n'
)
PYTHON = (  # the remote Python: reports its version, makes a venv whose pip counts its installs
    "#!/bin/bash\n"
    'if [ "$1" = -c ]; then echo "${FAKE_PY_VERSION:-3.12}"; exit 0; fi\n'
    'mkdir -p "$3/bin"\n'
    'printf \'#!/bin/bash\\necho x >> "$HOME/pip-installs"\\n'
    '[ ! -f "$HOME/pip-fails" ] || { rm "$HOME/pip-fails"; echo pip broke; exit 1; }\\n\' > "$3/bin/pip"\n'
    'chmod +x "$3/bin/pip"\n'
)


def _exe(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    path.chmod(path.stat().st_mode | stat.S_IXUSR)
    return path


def _fakes(bin_dir: Path, home: Path, *, scp_fails: int = 0) -> None:
    shell = "/bin/zsh" if Path("/bin/zsh").exists() else "/bin/sh"
    plant = f"GIT_DIR=/nonexistent MAXIM_OVERDRIVE_UNLOCKED=1 TMPDIR={home.parent / 'remote-tmp'}/"
    shims = home.parent / "shims"
    host = f'{{ [ "$4" = "{HOST}" ] || [ "$4" = "{ALIAS}" ]; }}'
    _exe(
        bin_dir / "ssh",
        f'#!/bin/bash\n{RESOLVE}[ "$3" = -- ] && {host} || {{ echo "ssh: bad argv for $4" >&2; exit 255; }}\n'
        f'cd "{home}" && exec /usr/bin/env -i PATH="{shims}":/usr/bin:/bin HOME="{home}" {plant} {shell} -c "$5"\n',
    )
    drops = home / ".drops"
    _exe(
        bin_dir / "scp",
        '#!/bin/bash\n[ "$4" = -- ] || exit 1\n'
        f'n=$(cat "{drops}" 2>/dev/null || echo 0)\n'
        f'if [ "$n" -lt {scp_fails} ]; then echo $((n+1)) > "{drops}"\n'
        f'  echo "lost connection to {HOST}" >&2; exit 1; fi\n'
        f'[ "${{6%%:*}}" = "{HOST}" ] || [ "${{6%%:*}}" = "{ALIAS}" ] || exit 1\n'
        f'dest="{home}/${{6#*:}}"; [ -d "$(dirname "$dest")" ] || {{ echo "scp: no directory" >&2; exit 1; }}\n'
        'cp "$5" "$dest"\n',
    )


def _commit(repo: Path, path: str, text: str, message: str, *extra: str) -> None:
    (repo / path).parent.mkdir(parents=True, exist_ok=True)
    (repo / path).write_text(text)
    git(repo, "add", "-A")
    git(repo, "commit", "-q", *extra, "-m", message)


@pytest.fixture
def world(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, Path]:
    origin, home = tmp_path / "origin", tmp_path / "home"
    home.mkdir()
    (tmp_path / "remote-tmp").mkdir()
    (tmp_path / "shims").mkdir()
    origin.mkdir()
    git(origin, "init", "-q", "-b", "main")
    _exe(origin / "scripts" / "prepush.sh", PASSING)
    (origin / "constraints").mkdir()
    (origin / "constraints" / "py3.12.txt").write_text("numpy==1\n")
    _commit(origin, "pyproject.toml", "[project]\n", "base")
    git(tmp_path, "clone", "-q", str(origin), "local")
    local = tmp_path / "local"
    git(local, "checkout", "-q", "-b", BRANCH)
    _commit(local, "work.txt", "a change\n", "work")
    _fakes(tmp_path / "bin", home)
    python = _exe(tmp_path / "fakepy", PYTHON)
    monkeypatch.setenv("PATH", f"{tmp_path / 'bin'}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setenv("OVERDRIVE_REMOTE", HOST)
    monkeypatch.setenv("GIT_DIR", "/nonexistent")  # the script's own git calls must not inherit it
    return {"tmp": tmp_path, "origin": origin, "home": home, "local": local, "python": python, "work": tmp_path / "w"}


def _args(w: dict[str, Path], *branches: str, clone: str = "session-repo") -> list[str]:
    paths = ["--repo", str(w["local"]), "--work", str(w["work"]), "--python", str(w["python"])]
    return ["--clone", clone, "--gate-root", "gate", *paths, *branches]


def _clone(w: dict[str, Path]) -> Path:
    return w["home"] / "gate" / "session-repo"


def _head(w: dict[str, Path]) -> str:
    return git(w["local"], "rev-parse", BRANCH).stdout.strip()


def _private_value_anywhere(w: dict[str, Path]) -> list[Path]:
    """Files holding the host, outside the fake ssh and scp (which must name it to check their argv)."""
    roots = [w["home"], w["local"], w["origin"], w["work"]]
    return [p for r in roots for p in r.rglob("*") if p.is_file() and HOST.encode() in p.read_bytes()]


def test_a_branch_whose_name_has_a_slash_is_gated_detached_and_its_pass_line_printed(
    world: dict[str, Path], capsys: pytest.CaptureFixture[str]
) -> None:
    assert rg.main(_args(world, BRANCH)) == 0
    out = capsys.readouterr()
    assert out.out.strip() == f"{BRANCH}: prepush: PASS {_head(world)[:12]} (base stub)"
    worktree = _clone(world) / ".worktrees" / WT
    assert git(worktree, "rev-parse", "HEAD").stdout.strip() == _head(world)
    assert git(worktree, "symbolic-ref", "-q", "HEAD", check=False).returncode != 0  # detached: no remote branch
    assert git(_clone(world), "branch", "--list", BRANCH).stdout == ""
    assert HOST not in out.out + out.err
    assert not _private_value_anywhere(world)


def test_a_new_commit_and_a_rewritten_branch_are_each_gated_at_their_new_head(world: dict[str, Path]) -> None:
    assert rg.main(_args(world, BRANCH)) == 0
    _commit(world["local"], "work.txt", "more\n", "more")
    assert rg.main(_args(world, BRANCH)) == 0  # the worktree moved to the new head (verdict checks the HEAD line)
    _commit(world["local"], "work.txt", "rewritten\n", "rewritten", "--amend")
    assert rg.main(_args(world, BRANCH)) == 0  # a non-fast-forward: the "+" refspec takes it
    assert git(_clone(world) / ".worktrees" / WT, "rev-parse", "HEAD").stdout.strip() == _head(world)


def test_a_worktree_removed_by_hand_is_added_again(world: dict[str, Path]) -> None:
    assert rg.main(_args(world, BRANCH)) == 0
    git(_clone(world), "worktree", "remove", "--force", f".worktrees/{WT}")
    assert rg.main(_args(world, BRANCH)) == 0  # with `-b`, the branch left behind would refuse this
    shutil.rmtree(_clone(world) / ".worktrees" / WT)  # deleted, still registered: `worktree prune` forgets it
    assert rg.main(_args(world, BRANCH)) == 0


def test_a_worktree_on_another_branch_is_refused_and_its_message_reaches_stderr(
    world: dict[str, Path], capsys: pytest.CaptureFixture[str]
) -> None:
    assert rg.main(_args(world, BRANCH)) == 0
    git(_clone(world) / ".worktrees" / WT, "checkout", "-q", "-b", "someone-else")
    assert rg.main(_args(world, BRANCH)) == 1
    err = capsys.readouterr().err
    assert f".worktrees/{WT} is on someone-else, not {BRANCH}" in err


def test_a_failing_gate_exits_nonzero_and_masks_the_remote_home_user_temp_and_host(
    world: dict[str, Path], capsys: pytest.CaptureFixture[str]
) -> None:
    stub = FAILING.replace("$TMPDIR_SEEN", str(world["tmp"] / "remote-tmp"))  # the gate's env has no TMPDIR
    _commit(world["local"], "scripts/prepush.sh", stub, "a failing gate")
    assert rg.main(_args(world, BRANCH)) == 1
    err = capsys.readouterr().err
    assert "FAILED tests/test_x.py::test_y" in err
    assert "(exit 3)" in err
    assert "godot=<home>/gate/godot/Godot.app/Contents/MacOS/Godot tmp=<tmp>" in err
    assert "ran as <user>, alone" in err  # the remote user outside any path: only the user mask hides it
    assert str(world["home"]) not in err
    assert getpass.getuser() not in err
    assert HOST not in err


def test_the_whole_log_is_kept_masked_and_a_failure_names_it(
    world: dict[str, Path], capsys: pytest.CaptureFixture[str]
) -> None:
    # Dev velocity V2: the remote once kept only its last 40 lines, so a failure early in pytest's output was lost.
    stub = '#!/bin/bash\necho "FAILED early in $HOME"\nfor i in $(seq 100); do echo "line $i"; done\nexit 3\n'
    _commit(world["local"], "scripts/prepush.sh", stub, "a long failing gate")
    assert rg.main(_args(world, BRANCH)) == 1
    err = capsys.readouterr().err
    log = world["work"] / f"{WT}.log"
    assert "FAILED early" not in err  # beyond the tail shown
    assert f"the full log: {WT}.log in --work" in err
    text = log.read_text()
    assert "FAILED early in <home>\n" in text
    assert "line 1\n" in text
    assert "line 100\n" in text
    assert str(world["home"]) not in text


def test_a_passing_gate_keeps_its_log_too(world: dict[str, Path]) -> None:
    assert rg.main(_args(world, BRANCH)) == 0
    text = (world["work"] / f"{WT}.log").read_text()
    assert "prepush: PASS" in text
    assert "workers=auto" in text  # one per core unless --workers says otherwise


def test_workers_reach_the_gate_and_none_is_refused(world: dict[str, Path], capsys: pytest.CaptureFixture[str]) -> None:
    # Sessions gating at once share the remote's cores; the gate's env -i would drop a variable set by hand.
    assert rg.main([*_args(world, BRANCH), "--workers", "3"]) == 0
    assert "workers=3" in (world["work"] / f"{WT}.log").read_text()
    assert rg.main([*_args(world, BRANCH), "--workers", "0"]) == 1
    assert "--workers 0: a gate needs at least one" in capsys.readouterr().err


def test_a_refusal_before_the_gate_leaves_no_older_log(world: dict[str, Path], monkeypatch: pytest.MonkeyPatch) -> None:
    assert rg.main(_args(world, BRANCH)) == 0
    assert (world["work"] / f"{WT}.log").exists()
    git(_clone(world) / ".worktrees" / WT, "checkout", "-q", "-b", "someone-else")
    assert rg.main(_args(world, BRANCH)) == 1
    assert not (world["work"] / f"{WT}.log").exists()  # the PASS above must not read as this run's
    git(_clone(world) / ".worktrees" / WT, "checkout", "-q", "--detach")
    assert rg.main(_args(world, BRANCH)) == 0
    assert rg.main([*_args(world, BRANCH), "--base", "origin/mian"]) == 1  # refused here, before any copy
    assert not (world["work"] / f"{WT}.log").exists()
    assert rg.main(_args(world, BRANCH)) == 0
    monkeypatch.setenv("OVERDRIVE_REMOTE", "unknown-host")  # the fake ssh refuses it: prepare fails first
    assert rg.main(_args(world, BRANCH)) == 1
    assert not (world["work"] / f"{WT}.log").exists()


def test_control_lines_inside_the_gates_output_are_not_taken(world: dict[str, Path]) -> None:
    # A failing test's captured output reaches column 0 of the whole log: it may spell any control line.
    spelled = "echo 'remote-gate: PRIVATE home tests'\necho 'remote-gate: HEAD " + "b" * 40 + "'\n"
    pass_line = PASSING.splitlines()[-1]  # the real head's PASS line
    _commit(world["local"], "scripts/prepush.sh", f"#!/bin/bash\n{spelled}{pass_line}\n", "spells control lines")
    assert rg.main(_args(world, BRANCH)) == 0  # the later HEAD line is output, not a second gated commit
    assert "remote-gate: PRIVATE home tests" in (world["work"] / f"{WT}.log").read_text()  # output, not a mask
    _commit(world["local"], "scripts/prepush.sh", f"#!/bin/bash\n{pass_line}\necho 'FAILED x'\n", "pass not last")
    assert rg.main(_args(world, BRANCH)) == 1  # a PASS line that isn't the gate's last line is no verdict


@pytest.mark.parametrize("remote", [HOST, ALIAS])
def test_a_connection_failure_shows_ssh_stderr_with_the_alias_and_resolved_host_masked(
    world: dict[str, Path], monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], remote: str
) -> None:
    monkeypatch.setenv("OVERDRIVE_REMOTE", remote)
    lines = [
        f"ssh: connect to host {HOST} port 22: timed out ({remote})",
        "Connection closed by 100.64.1.2 port 22",
        "Connection reset by fd7a:115c:a1e0::1234%utun3 port 22",
        "kex_exchange_identification: [fd7a:115c:a1e0:0:0:0:0:99]:22 hung up",
        f"remote-user@{HOST}: Permission denied (publickey).",
    ]
    refused = "".join(f'echo "{line}" >&2\n' for line in lines) + "exit 255\n"
    _exe(world["tmp"] / "bin" / "ssh", f"#!/bin/bash\n{RESOLVE}{refused}")
    assert rg.main(_args(world, BRANCH)) == 1
    err = capsys.readouterr().err
    assert "ssh: connect to host <remote> port 22: timed out (<remote>)" in err
    assert "Connection closed by <address> port 22" in err
    assert "Connection reset by <address> port 22" in err
    assert "kex_exchange_identification: <address>:22 hung up" in err
    assert "<user>@<remote>: Permission denied" in err  # before the PRIVATE lines: only `ssh -G` names the user
    for private in (HOST, ALIAS, "remote-user", "100.64", "fd7a", ":99"):
        assert private not in err


def test_a_remote_ssh_cannot_resolve_is_refused_with_the_alias_masked(
    world: dict[str, Path], monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("OVERDRIVE_REMOTE", ALIAS)
    _exe(world["tmp"] / "bin" / "ssh", f'#!/bin/bash\necho "ssh: bad config for {ALIAS}" >&2\nexit 255\n')
    assert rg.main(_args(world, BRANCH)) == 1
    err = capsys.readouterr().err
    assert "ssh could not resolve the remote: ssh: bad config for <remote>" in err
    assert list(world["home"].iterdir()) == []


def test_an_alias_is_gated_like_a_host(world: dict[str, Path], monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OVERDRIVE_REMOTE", ALIAS)
    assert rg.main(_args(world, BRANCH)) == 0


@pytest.mark.parametrize(
    ("flag", "value"),
    [
        ("--clone", "repo"),
        ("--clone", "../overdrive-gate/repo"),
        ("--clone", "overdrive-gate/x-repo"),
        ("--clone", "-repo"),
        ("--gate-root", "gate/.."),
        ("--gate-root", "/abs"),
        ("--gate-root", "overdrive-gate/repo"),  # a clone inside the shared clone's working tree
        ("--remote", "-oProxyCommand=touch pwned"),
        ("--remote", ""),
    ],
)
def test_an_unsafe_clone_root_or_remote_is_refused_before_anything_runs(
    world: dict[str, Path], flag: str, value: str
) -> None:
    assert rg.main([*_args(world, BRANCH), f"{flag}={value}"]) == 1
    assert not world["work"].exists()
    assert list(world["home"].iterdir()) == []


@pytest.mark.parametrize("branch", ["-x", "a/../b", "a//b", "phase1/$(touch pwned)", "a+b", "a b"])
def test_a_branch_name_outside_the_safe_alphabet_is_refused_before_anything_runs(
    world: dict[str, Path], branch: str
) -> None:
    assert rg.main(_args(world, "--", branch)) == 1  # "--": argparse would read "-x" as an option
    assert list(world["home"].iterdir()) == []


def test_a_clone_that_resolves_to_the_shared_one_is_refused_on_the_remote(
    world: dict[str, Path], capsys: pytest.CaptureFixture[str]
) -> None:
    shared = world["home"] / "overdrive-gate" / "repo"
    git(world["tmp"], "clone", "-q", str(world["origin"]), str(shared))
    (world["home"] / "gate").mkdir()
    (world["home"] / "gate" / "session-repo").symlink_to(shared)
    assert rg.main(_args(world, BRANCH)) == 1
    assert "resolves to or inside the clone every session shares" in capsys.readouterr().err
    assert not (shared / ".git" / "remote-gate").exists()


def test_a_clone_that_resolves_inside_the_shared_one_is_refused_on_the_remote(
    world: dict[str, Path], capsys: pytest.CaptureFixture[str]
) -> None:
    shared = world["home"] / "overdrive-gate" / "repo"
    git(world["tmp"], "clone", "-q", str(world["origin"]), str(shared))
    (world["home"] / "gate").symlink_to(shared / "nested")  # gate/session-repo lands in the shared working tree
    (shared / "nested").mkdir()
    assert rg.main(_args(world, BRANCH)) == 1
    assert "resolves to or inside the clone every session shares" in capsys.readouterr().err
    assert list((shared / "nested").iterdir()) == []  # refused before anything was cloned into the shared tree


def test_an_option_shaped_remote_is_refused_by_name_not_only_by_ssh(world: dict[str, Path]) -> None:
    with pytest.raises(rg.GateRefused, match="no usable remote"):
        rg.config([*_args(world, BRANCH), "--remote=-oProxyCommand=touch pwned"])


def test_no_remote_is_refused(world: dict[str, Path], monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("OVERDRIVE_REMOTE")
    monkeypatch.setattr(sys, "argv", ["remote_gate.py", *_args(world, BRANCH)])
    assert rg.main() == 1


def test_a_bundle_that_misses_the_local_head_is_refused_before_it_is_copied(
    world: dict[str, Path], monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(rg, "local_head", lambda repo, branch: "f" * 40)  # the branch moved after it was read
    assert rg.main(_args(world, BRANCH)) == 1
    assert "not the local head ffffffffffff" in capsys.readouterr().err
    assert not list((_clone(world) / ".git" / "remote-gate").glob("*.bundle"))


def test_a_stale_bundle_head_is_refused(world: dict[str, Path]) -> None:
    bundle = world["work"] / "b.bundle"
    rg.make_bundle(world["local"], BRANCH, "origin/main", bundle)
    rg.check_bundle(world["local"], bundle, BRANCH, rg.local_head(world["local"], BRANCH))
    _commit(world["local"], "work.txt", "a later change\n", "later")
    with pytest.raises(rg.GateRefused, match="not the local head"):
        rg.check_bundle(world["local"], bundle, BRANCH, rg.local_head(world["local"], BRANCH))


def test_a_branch_with_nothing_over_the_base_is_bundled_whole_and_a_mistyped_base_refused(
    world: dict[str, Path],
) -> None:
    git(world["local"], "branch", "phase1/same", "origin/main")
    bundle = world["work"] / "same.bundle"
    rg.make_bundle(world["local"], "phase1/same", "origin/main", bundle)
    rg.check_bundle(world["local"], bundle, "phase1/same", rg.local_head(world["local"], "phase1/same"))
    with pytest.raises(rg.GateRefused, match="could not bundle"):
        rg.make_bundle(world["local"], "no-such-branch", "origin/main", world["work"] / "x.bundle")
    with pytest.raises(rg.GateRefused, match="not a local branch"):
        rg.local_head(world["local"], "no-such-branch")
    with pytest.raises(rg.GateRefused, match="base origin/mian is not a commit"):
        rg.make_bundle(world["local"], BRANCH, "origin/mian", world["work"] / "y.bundle")


@pytest.mark.parametrize("remote", [HOST, ALIAS])
def test_a_dropped_copy_is_retried_once_and_two_drops_refuse(
    world: dict[str, Path], monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], remote: str
) -> None:
    monkeypatch.setenv("OVERDRIVE_REMOTE", remote)  # as the alias, only the resolved-host mask hides scp's host
    _fakes(world["tmp"] / "bin", world["home"], scp_fails=1)
    assert rg.main(_args(world, BRANCH)) == 0
    (world["home"] / ".drops").write_text("-5")  # five more drops: both attempts fail
    assert rg.main(_args(world, BRANCH)) == 1
    err = capsys.readouterr().err
    assert "(twice): lost connection to <remote>" in err
    assert HOST not in err


def test_the_venv_is_rebuilt_when_the_lock_or_pyproject_changes_and_only_then(world: dict[str, Path]) -> None:
    installs = world["home"] / "pip-installs"
    assert rg.main(_args(world, BRANCH)) == 0
    assert rg.main(_args(world, BRANCH)) == 0
    assert len(installs.read_text().split()) == 1
    _commit(world["local"], "pyproject.toml", "[project]\nname = 'x'\n", "pyproject")
    assert rg.main(_args(world, BRANCH)) == 0
    stale = _clone(world) / ".worktrees" / WT / ".venv" / "stale-package"
    stale.write_text("from the old lock\n")
    _commit(world["local"], "constraints/py3.12.txt", "numpy==2\n", "lock")
    assert rg.main(_args(world, BRANCH)) == 0
    assert len(installs.read_text().split()) == 3
    assert not stale.exists()  # rebuilt from nothing, not over the old venv
    other = _exe(world["tmp"] / "otherpy", PYTHON)  # another interpreter at the same version
    assert rg.main([*_args(world, BRANCH)[:-1], "--python", str(other), BRANCH]) == 0
    assert len(installs.read_text().split()) == 4


def test_a_child_that_reads_stdin_cannot_swallow_the_rest_of_the_remote_script(world: dict[str, Path]) -> None:
    _exe(world["python"], PYTHON.replace('mkdir -p "$3/bin"', 'cat > /dev/null; mkdir -p "$3/bin"'))
    assert rg.main(_args(world, BRANCH)) == 0  # bash -s reads byte by byte: without </dev/null cat eats the rest


def test_a_failed_install_shows_its_log_and_is_rebuilt_next_time(
    world: dict[str, Path], capsys: pytest.CaptureFixture[str]
) -> None:
    (world["home"] / "pip-fails").write_text("")
    assert rg.main(_args(world, BRANCH)) == 1
    err = capsys.readouterr().err
    assert "pip broke" in err
    assert "(exit 4)" in err
    assert "pip broke" in (world["work"] / f"{WT}.log").read_text()  # the remote's stderr is kept with its stdout
    assert rg.main(_args(world, BRANCH)) == 0  # no stamp was written, so the half-built venv was rebuilt
    assert len((world["home"] / "pip-installs").read_text().split()) == 2


def test_a_python_with_no_lockfile_for_its_version_is_refused(
    world: dict[str, Path], capsys: pytest.CaptureFixture[str]
) -> None:
    _exe(world["python"], PYTHON.replace("${FAKE_PY_VERSION:-3.12}", "3.99"))
    assert rg.main(_args(world, BRANCH)) == 1
    assert "no lockfile constraints/py3.99.txt" in capsys.readouterr().err


def _lock(w: dict[str, Path], pid: str | None) -> Path:
    """The branch's lock as another gate would leave it: the directory, holding ``pid`` (none: just made)."""
    lock = _clone(w) / ".git" / "remote-gate" / f"{WT}.lock"
    lock.mkdir()
    if pid is not None:
        (lock / "pid").write_text(f"{pid}\n")
    return lock


DEAD = "2147483646"  # no such process


def test_a_live_or_starting_gate_refuses_a_second_and_a_dead_one_is_recovered(
    world: dict[str, Path], capsys: pytest.CaptureFixture[str]
) -> None:
    assert rg.main(_args(world, BRANCH)) == 0
    lock = _clone(world) / ".git" / "remote-gate" / f"{WT}.lock"
    assert not lock.exists()  # removed on exit
    _lock(world, str(os.getpid()))  # a live process holds it
    assert rg.main(_args(world, BRANCH)) == 1
    assert f"a gate for {BRANCH} is still running (pid {os.getpid()})" in capsys.readouterr().err
    assert (lock / "pid").read_text().strip() == str(os.getpid())
    shutil.rmtree(lock)
    _lock(world, None)  # made, its pid not yet written: never taken for stale
    assert rg.main(_args(world, BRANCH)) == 1
    assert "still running (pid starting)" in capsys.readouterr().err
    shutil.rmtree(lock)
    _lock(world, DEAD)
    assert rg.main(_args(world, BRANCH)) == 0
    assert not lock.exists()
    assert not lock.with_name(f"{WT}.lock.recover").exists()


def test_only_one_gate_recovers_a_dead_lock(world: dict[str, Path], capsys: pytest.CaptureFixture[str]) -> None:
    assert rg.main(_args(world, BRANCH)) == 0
    lock = _lock(world, DEAD)
    lock.with_name(f"{WT}.lock.recover").mkdir()  # another gate is recovering it right now
    assert rg.main(_args(world, BRANCH)) == 1
    assert "being recovered by another gate" in capsys.readouterr().err
    assert (lock / "pid").read_text().strip() == DEAD


TAKE = 'printf "%s\\n" "$LIVE" > "$d/pid"'  # a live gate's pid, written into the lock at "$d"


@pytest.mark.parametrize(
    ("command", "when", "how"),
    [  # the race at each step: a live gate takes the lock between this gate's checks and its own mkdir
        ("mkdir", '*.recover) d="${1%.recover}"', TAKE),
        ("rm", '*.lock) d="$2"', f'/bin/rm -rf "$d"; /bin/mkdir "$d"; {TAKE}; exit 0'),
    ],
)
def test_a_gate_that_takes_a_dead_lock_first_is_never_removed(
    world: dict[str, Path], capsys: pytest.CaptureFixture[str], command: str, when: str, how: str
) -> None:
    assert rg.main(_args(world, BRANCH)) == 0
    lock = _lock(world, DEAD)
    shim = f'#!/bin/bash\nLIVE={os.getpid()}\ncase "${{!#}}" in {when}; {how} ;; esac\nexec /bin/{command} "$@"\n'
    _exe(world["tmp"] / "shims" / command, shim)
    assert rg.main(_args(world, BRANCH)) == 1
    assert f"a gate for {BRANCH} is started just now" in capsys.readouterr().err
    assert (lock / "pid").read_text().strip() == str(os.getpid())  # the winner's lock is intact
    assert not lock.with_name(f"{WT}.lock.recover").exists()  # and the next recovery isn't blocked


def test_ssh_masks_cover_proxyjump_hosts_and_users(world: dict[str, Path]) -> None:
    jumps = "proxyjump hopper@jump-one.invalid:2222,jump-two.invalid"
    _exe(world["tmp"] / "bin" / "ssh", f'#!/bin/bash\nprintf "hostname {HOST}\\nuser remote-user\\n{jumps}\\n"\n')
    masks = rg.ssh_masks(ALIAS)
    text = "ssh: Could not resolve hostname jump-one.invalid as hopper, then jump-two.invalid"
    assert rg.masked(text, masks) == "ssh: Could not resolve hostname <jump> as <user>, then <jump>"


def test_a_remote_account_that_prefixes_the_local_one_never_leaves_the_rest_of_the_local_name(
    world: dict[str, Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    # B46: a substring mask once printed `/Users/<user>` and then the rest of the local account name.
    home = world["tmp"] / "remote-user-local"  # the remote account (`remote-user`, from ssh -G) is its prefix
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setattr(rg.getpass, "getuser", lambda: "remote-user-local")
    cfg, _ = rg.config(_args(world, BRANCH))
    shown = rg.masked(f"scp: {home}/w/x.bundle: lost; ran as remote-user-local, then remote-user.", cfg.masks)
    assert shown == "scp: <home>/w/x.bundle: lost; ran as <user>, then <user>."


def test_the_address_masks_leave_test_ids_times_and_versions_alone() -> None:
    text = "FAILED tests/test_x.py::add_case at 12:34:56 on Python 3.12.1, ports 22: ok, a :: b"
    assert rg.masked(text, ()) == text
    assert rg.masked("from ::1 and 10.0.0.7 and [::ffff:10.0.0.8]:22", ()) == (
        "from <address> and <address> and <address>:22"
    )


def test_an_address_ending_a_sentence_or_a_field_is_still_masked() -> None:
    text = "closed by 100.64.1.2. Then fd7a::1. Then ::ffff:10.0.0.9: and fe80::2:"
    assert rg.masked(text, ()) == "closed by <address>. Then <address>. Then <address>: and <address>:"
    ending_in_colons = "Connection to 2001:db8:: closed. fd7a::: x, ssh: connect to host 1:: port 22"
    assert (
        rg.masked(ending_in_colons, ())
        == "Connection to <address> closed. <address>: x, ssh: connect to host <address> port 22"
    )
    kept = "version 1.2.3.4.5 and 1.2.3.4.5.6, a dotted 10.0.0.7.1, and test_x.py::case"
    assert rg.masked(kept, ()) == kept


def test_the_verdict_takes_only_a_pass_for_the_head_the_remote_gated() -> None:
    head = "a" * 40

    def remote(text: str, code: int = 0) -> object:
        return rg.Remote(tuple(text.splitlines()), (), code, ())

    good = f"remote-gate: HEAD {head}\nprepush: PASS {head[:12]} (base x)\n"
    assert rg.verdict(remote(good), head) == f"prepush: PASS {head[:12]} (base x)"
    assert rg.verdict(remote(good.replace(f"PASS {head[:12]}", f"PASS {head[:14]}")), head)  # a longer short sha
    with pytest.raises(rg.GateRefused, match="gated"):
        rg.verdict(remote(good.replace(head, "b" * 40, 1)), head)  # the remote gated another commit
    with pytest.raises(rg.GateRefused, match="exit 1"):
        rg.verdict(remote(good, 1), head)  # a PASS line with a failing exit
    with pytest.raises(rg.GateRefused, match="failed"):
        rg.verdict(remote(f"remote-gate: HEAD {head}\nprepush: PASS {'b' * 12} (base x)\n"), head)


def test_the_pass_pattern_matches_the_line_prepush_prints_and_not_its_dirty_line() -> None:
    text = (ROOT / "scripts" / "prepush.sh").read_text()
    formats = re.findall(r"printf '\\nprepush: PASS ([^']*)\\n'", text)
    clean = [f for f in formats if f.startswith("%s")]
    dirty = [f for f in formats if not f.startswith("%s")]
    assert len(clean) == 1, formats
    assert len(dirty) == 1, formats
    assert rg.PASS.match("prepush: PASS " + clean[0] % ("0123456789ab", "origin/main", ""))
    assert not rg.PASS.match("prepush: PASS " + dirty[0].replace("%s", "0123456789ab"))


def test_the_script_carries_no_host_address_or_home_path() -> None:
    text = (ROOT / "scripts" / "remote_gate.py").read_text()
    assert not re.search(r"\b\d{1,3}(\.\d{1,3}){3}\b", text)  # no IP address
    assert "/Users/" not in text
    assert "/home/" not in text
    assert not re.search(r"[a-z0-9-]+\.(org|com|net|ts\.net|local)\b", text)  # no host name


def test_an_explicit_godot_with_a_space_reaches_the_gate_whole(
    world: dict[str, Path], capsys: pytest.CaptureFixture[str]
) -> None:
    _commit(world["local"], "scripts/prepush.sh", FAILING, "show godot")
    assert rg.main([*_args(world, BRANCH)[:-1], "--godot", "/opt/my godot/Godot", BRANCH]) == 1
    assert "godot=/opt/my godot/Godot " in capsys.readouterr().err
