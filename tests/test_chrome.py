"""``scripts/chrome.py`` (O198) against a fake Chrome: the pins, where the binary is looked for, the version check, and
each way the DevTools pipe can fail. The real browser runs in stage 1c's page tests, under ``MAXIM_OVERDRIVE_CHROME``.
"""

from __future__ import annotations

import hashlib
import importlib.util
import itertools
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("chrome", ROOT / "scripts" / "chrome.py")
assert _spec is not None
assert _spec.loader is not None
chrome = sys.modules["chrome"] = importlib.util.module_from_spec(_spec)  # its dataclass reads its module
_spec.loader.exec_module(chrome)
PINNED = chrome.pins()
WANT = f"Google Chrome for Testing {PINNED['CHROME_VERSION']}"
INSTALLER = ROOT / "ci" / "install_chrome.sh"

_FAKE = """#!{python}
import json, os, select, sys
MODE = {mode!r}
if MODE in ("deaf", "mute") and ("--version" in sys.argv) == (MODE == "mute"):
    select.select([], [], [])  # blocks for ever: reads nothing, says nothing
if "--version" in sys.argv:
    print({said!r})
    sys.exit({code})
if MODE in ("exit", "lingers", "outlives"):
    sys.stderr.write("the fake's last words\\n")
    if MODE in ("lingers", "outlives"):  # as a dying Chrome may: its pipe ends before its process does
        os.close(4)
        select.select([], [], [], 1.0 if MODE == "lingers" else None)
    sys.exit(3)
ENABLED = set()  # as Chrome: a domain's events come only once the page has enabled it
def send(m):
    if "method" in m and m["method"].split(".")[0] not in ENABLED and MODE != "stream":
        return
    os.write(4, json.dumps(m).encode() + b"\\0")
def answer(m):
    i, method, params = m["id"], m["method"], m["params"]
    if method.endswith(".enable"):
        ENABLED.add(method.split(".")[0])
    if MODE == "error":
        return send({{"id": i, "error": {{"message": "nope"}}}})
    if method == "Target.createTarget":
        return send({{"id": i, "result": {{"targetId": "t"}}}})
    if method == "Target.attachToTarget":
        return send({{"id": i, "result": {{"sessionId": "s"}}}})
    if method == "Page.navigate":  # the reply, another session's load, this page's events, then its load
        send({{"id": i, "result": {{}}}})
        send({{"method": "Page.loadEventFired", "sessionId": "another", "params": {{}}}})
        said = lambda kind, text: {{"type": kind, "args": [{{"type": "string", "value": text}}]}}
        logged = lambda level, text: {{"entry": {{"level": level, "text": text}}}}
        for session, method, params in [
            ("s", "Runtime.exceptionThrown", {{"exceptionDetails": {{"text": "boom"}}}}),
            ("s", "Runtime.consoleAPICalled", said("log", "fine")),
            ("s", "Runtime.consoleAPICalled", said("error", "shader")),
            ("s", "Runtime.consoleAPICalled", said("assert", "held")),
            ("another", "Runtime.consoleAPICalled", said("error", "theirs")),
            ("s", "Log.entryAdded", logged("warning", "w")),
            ("s", "Log.entryAdded", logged("error", "WebGL")),
        ]:
            send({{"method": method, "sessionId": session, "params": params}})
        return send({{"method": "Page.loadEventFired", "sessionId": "s", "params": {{}}}})
    if method == "Runtime.evaluate" and params["expression"] == "throw":
        return send({{"id": i, "result": {{"exceptionDetails": {{"exception": {{"description": "Error: x"}}}}}}}})
    if method == "Runtime.evaluate":
        return send({{"id": i, "result": {{"result": {{"value": params["expression"]}}}}}})
    return send({{"id": i, "result": {{}}}})
buffer = b""
while True:
    chunk = os.read(3, 65536)
    if not chunk:
        sys.exit(0)
    buffer += chunk
    while b"\\0" in buffer:
        raw, buffer = buffer.split(b"\\0", 1)
        m = json.loads(raw)
        if MODE == "silent":
            continue
        if m["method"] == "Browser.close":
            sys.exit(0)
        if MODE in ("stream", "trickle", "once"):  # the first command's reply, then
            os.write(4, json.dumps({{"id": m["id"], "result": {{}}}}).encode() + b"\\0")
            if MODE == "once":  # ... gone
                sys.stderr.write("the fake's last words\\n")
                sys.exit(3)
            while True:  # ... events without end, or bytes with no message end; no other reply
                if MODE == "stream":
                    send({{"method": "Runtime.consoleAPICalled", "params": {{"type": "log", "args": []}}}})
                else:
                    os.write(4, b"x" * 4096)
        if MODE in ("garbage", "array", "huge"):
            os.write(4, {{"garbage": b"not json\\0", "array": b"[1]\\0", "huge": b"x" * 5000}}[MODE])
            continue
        answer(m)
"""


def _fake(tmp_path: Path, mode: str = "ok", said: str = WANT, code: int = 0) -> Path:
    path = tmp_path / "fake-chrome"
    path.write_text(_FAKE.format(python=sys.executable, mode=mode, said=said, code=code), encoding="utf-8")
    path.chmod(0o755)
    return path


ENV = {"PATH": "/usr/bin:/bin"}


# --- the pins and the binary -----------------------------------------------------------------------------------------


def test_the_pins_name_a_version_and_a_build_for_each_platform() -> None:
    assert PINNED["CHROME_VERSION"].count(".") == 3
    for key in chrome.PLATFORM_BIN.values():
        assert PINNED[key].endswith("/chrome-headless-shell")
        assert len(PINNED[key.removesuffix("_BIN") + "_SHA256"]) == 64
    needed = "".join(f"{k}=v\n" for k in (*chrome.PINNED_KEYS, *chrome.PLATFORM_BIN.values()))
    assert chrome.pins("# a comment\n\n" + needed)["CHROME_VERSION"] == "v"


@pytest.mark.parametrize(
    ("text", "match"),
    [
        ("CHROME_VERSION=1 # a comment\n", "line 1 isn't KEY=value"),
        ("chrome_version=1\n", "line 1 isn't KEY=value"),
        ("CHROME_VERSION=1\n", "lacks CHROME_RELEASE_URL"),
    ],
)
def test_a_pin_file_outside_its_form_is_refused(text: str, match: str) -> None:
    with pytest.raises(chrome.ChromeError, match=match):
        chrome.pins(text)


def test_the_default_install_is_under_the_homes_cache_at_the_pinned_version(tmp_path: Path) -> None:
    got = chrome.default_binary(PINNED, "linux", tmp_path)
    assert (
        got == tmp_path / ".cache/maxim-overdrive/chrome" / PINNED["CHROME_VERSION"] / PINNED["CHROME_LINUX_X86_64_BIN"]
    )
    with pytest.raises(chrome.ChromeError, match="no pinned Chrome build for win32"):
        chrome.default_binary(PINNED, "win32", tmp_path)


def test_chrome_is_the_env_s_else_the_default_and_never_a_missing_file(tmp_path: Path) -> None:
    fake = _fake(tmp_path)
    assert chrome.find({"CHROME": str(fake)}, PINNED) == fake
    with pytest.raises(chrome.ChromeError, match=r"install the pinned build with ci/install_chrome\.sh"):
        chrome.find({"CHROME": str(tmp_path / "nowhere")}, PINNED)
    installed = chrome.default_binary(PINNED, "linux", tmp_path / "home")
    with pytest.raises(chrome.ChromeError, match=f"no Chrome at {re.escape(str(installed))}:"):
        chrome.find({"HOME": str(tmp_path / "home")}, PINNED, "linux")
    installed.parent.mkdir(parents=True)
    installed.write_bytes(b"")
    assert chrome.find({"HOME": str(tmp_path / "home")}, PINNED, "linux") == installed
    with pytest.raises(chrome.ChromeError, match="neither CHROME nor HOME is set"):
        chrome.find({}, PINNED)


@pytest.mark.parametrize(("said", "code"), [("Google Chrome for Testing 1.2.3.4", 0), ("Chromium 1.0", 0), (WANT, 1)])
def test_any_build_but_the_pinned_one_is_refused(tmp_path: Path, said: str, code: int) -> None:
    with pytest.raises(chrome.ChromeError, match=r"not 'Google Chrome for Testing .*' \(ci/chrome.env\)"):
        chrome.check_version(_fake(tmp_path, said=said, code=code), PINNED, ENV)
    assert chrome.check_version(_fake(tmp_path), PINNED, ENV) == WANT


def test_the_check_says_what_it_found_or_why_it_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("CHROME", str(_fake(tmp_path)))
    assert chrome.main([]) == 0
    assert capsys.readouterr().out == f"chrome: {WANT} at {tmp_path / 'fake-chrome'}\n"
    monkeypatch.setenv("CHROME", str(tmp_path / "nowhere"))
    assert chrome.main([]) == 1
    assert capsys.readouterr().err.startswith("chrome: refused: no Chrome at ")
    broken = tmp_path / "chrome.env"
    broken.write_text("CHROME_VERSION=1 # a comment\n", encoding="utf-8")
    monkeypatch.setattr(chrome, "PINS", broken)
    assert chrome.main([]) == 1
    assert capsys.readouterr().err.startswith("chrome: refused: ci/chrome.env line 1 isn't KEY=value")


# --- the pipe --------------------------------------------------------------------------------------------------------


def test_a_tab_evaluates_reports_a_throw_and_keeps_what_the_page_threw(tmp_path: Path) -> None:
    with chrome.Browser(_fake(tmp_path), tmp_path / "work") as b:
        tab = b.open(tmp_path / "page.html")
        # Read by open itself, which waits for this tab's own load event, not the other session's that came first:
        # thrown, logged to the console as an error or a failed assert, and logged by Chrome as an error, all by
        # this tab; not its console.log or warning, and not another session's error.
        assert tab.errors == ["boom", "console.error: shader", "console.assert: held", "log: WebGL"]
        assert tab.evaluate("1 + 1") == "1 + 1"  # the fake echoes
        tab.until("true")
        with pytest.raises(chrome.ChromeError, match="the page threw evaluating 'throw': Error: x"):
            tab.evaluate("throw")
        assert tab.settled_errors() == tab.errors
    assert {p.name for p in (tmp_path / "work").iterdir()} == {"home", "tmp", "chrome.stderr"}  # all in the workdir


def test_an_error_reply_is_refused(tmp_path: Path) -> None:
    with (
        chrome.Browser(_fake(tmp_path, "error"), tmp_path / "work") as b,
        pytest.raises(chrome.ChromeError, match="nope"),
    ):
        b.open(tmp_path / "page.html")


def test_a_browser_that_never_answers_misses_its_deadline_and_is_killed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(chrome, "TIMEOUT_S", 0.2)
    b: Any = chrome.Browser(_fake(tmp_path, "silent"), tmp_path / "work")
    with b, pytest.raises(chrome.ChromeError, match="Chrome sent no reply before the deadline"):
        b.call("Browser.getVersion", {}, timeout_s=0.2)
    assert b._proc.returncode is not None  # the exit waited, then killed it
    assert b._proc.stdout.closed  # and closed its pipes
    assert b._proc.stdin.closed


@pytest.mark.parametrize("mode", ["exit", "lingers"])
def test_a_browser_that_exits_is_refused_by_its_exit_code(tmp_path: Path, mode: str) -> None:
    # Delta 4, P0: the code was read the moment the pipe ended, before the process had, so it was "exit None".
    with (
        chrome.Browser(_fake(tmp_path, mode), tmp_path / "work") as b,
        pytest.raises(chrome.ChromeError, match=r"Chrome closed its DevTools pipe \(exit 3\): the fake's last words"),
    ):
        b.open(tmp_path / "page.html")


def test_a_browser_whose_process_outlives_its_pipe_is_refused_without_a_code(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(chrome, "TIMEOUT_S", 0.5)  # the wait for its exit, and the exit's kill
    with (
        chrome.Browser(_fake(tmp_path, "outlives"), tmp_path / "work") as b,
        pytest.raises(chrome.ChromeError, match=r"closed its DevTools pipe \(exit None\): the fake's last words"),
    ):
        b.call("Browser.getVersion", {}, timeout_s=60)  # the pipe's end, not this wait, ends it however slow the start


@pytest.mark.parametrize("mode", ["stream", "trickle"])
def test_a_browser_that_keeps_sending_cannot_hold_a_wait_past_its_deadline(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, mode: str
) -> None:
    # Review round 1, lanes S2, and delta 1, D1 and D6: the deadline was checked only while the pipe was idle, so
    # events without end held a wait for ever, and bytes with no message end were bounded only by the size cap. The
    # refusal names the check under test: the idle path's says only "no reply before the deadline". Delta 2, N1: the
    # deadline passes on a clock the test moves, the moment the wait has read a chunk, so a pause in the fake's
    # sending can never decide which check fires.
    passed = [False]
    ticks = itertools.count()  # past the deadline, each reading is a second later, so the exit's close ends too
    clock = SimpleNamespace(monotonic=lambda: 3600.0 + next(ticks) if passed[0] else 0.0)
    chunk = chrome.Browser._chunk

    def chunk_then_pass_the_deadline(self: Any, deadline: float) -> bytes:
        # Delta 3, F1: with the check gone the wait would read for ever, so a bound turns that into a clean red.
        if passed[0]:
            assert next(read_past) < 1000, "the wait read 1000 chunks past its deadline"
        data: bytes = chunk(self, deadline)
        passed[0] = armed[0]
        return data

    armed = [False]
    read_past = itertools.count()
    monkeypatch.setattr(chrome, "time", clock)
    monkeypatch.setattr(chrome.Browser, "_chunk", chunk_then_pass_the_deadline)
    monkeypatch.setattr(chrome, "TIMEOUT_S", 0.5)  # the exit's wait: a sending fake never reads its close
    monkeypatch.setattr(chrome, "MAX_MESSAGE", 1 << 20)  # past the first chunk, so the deadline ends a trickle
    with chrome.Browser(_fake(tmp_path, mode), tmp_path / "work") as b:
        # answered before the clock moves: the sending has begun, so the pipe is never idle
        assert b.call("Browser.getVersion", {}, timeout_s=60) == {}
        armed[0] = True
        with pytest.raises(chrome.ChromeError, match="no reply before the deadline, though it kept sending"):
            b.call("Browser.getVersion", {}, timeout_s=60)


def test_a_browser_that_dies_between_commands_is_refused_with_its_last_words(tmp_path: Path) -> None:
    # Delta 1, D3: the next write was a bare BrokenPipeError, without Chrome's stderr.
    with chrome.Browser(_fake(tmp_path, "once"), tmp_path / "work") as b:
        assert b.call("Browser.getVersion", {}) == {}
        b._proc.wait()  # gone before the next command is written
        with pytest.raises(chrome.ChromeError, match=r"closed its DevTools pipe \(exit 3\): the fake's last words"):
            b.call("Browser.getVersion", {})


@pytest.mark.parametrize(
    ("mode", "match"),
    [
        ("garbage", "a message that isn't JSON: b'not json'"),
        ("array", "a message that isn't an object: b'\\[1\\]'"),
        ("huge", "Chrome sent over 1000 bytes with no message end"),
    ],
)
def test_output_outside_the_protocol_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, mode: str, match: str
) -> None:
    monkeypatch.setattr(chrome, "MAX_MESSAGE", 1000)
    with chrome.Browser(_fake(tmp_path, mode), tmp_path / "work") as b, pytest.raises(chrome.ChromeError, match=match):
        b.call(
            "Browser.getVersion", {}, timeout_s=60
        )  # the output, not this wait, ends it however slow the start (delta 5, O1)


def test_chrome_runs_sandboxed_on_its_pipe_with_no_port_and_no_cross_file_access() -> None:
    # Review round 1, trust S1 and S2: a flag that widens what a page may reach needs a decision, not a quick fix.
    assert "--remote-debugging-pipe" in chrome.FLAGS
    widening = ("--no-sandbox", "--remote-debugging-port", "--allow-file-access-from-files", "--disable-web-security")
    assert [f for f in chrome.FLAGS for w in widening if f.startswith(w)] == []


def test_a_version_check_that_never_ends_is_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(chrome, "TIMEOUT_S", 0.5)
    with pytest.raises(chrome.ChromeError, match=r"--version didn't finish in 0\.5 s"):
        chrome.check_version(_fake(tmp_path, "mute"), PINNED, ENV)


def test_a_browser_that_takes_no_input_misses_the_write_deadline(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(chrome, "TIMEOUT_S", 0.5)
    with (
        chrome.Browser(_fake(tmp_path, "deaf"), tmp_path / "work") as b,
        pytest.raises(chrome.ChromeError, match="Chrome took no input before the deadline"),
    ):
        b.call("Browser.getVersion", {"padding": "x" * (1 << 20)})  # more than a pipe holds


def test_a_browser_used_outside_its_with_is_refused(tmp_path: Path) -> None:
    b = chrome.Browser(tmp_path / "unused", tmp_path / "work")
    with pytest.raises(chrome.ChromeError, match="use it as a context manager"):
        b.call("Browser.getVersion", {})
    b.__exit__(None, None, None)  # nothing started, nothing to stop


# --- the installer ---------------------------------------------------------------------------------------------------


def _detected(tmp_path: Path, system: str, machine: str) -> subprocess.CompletedProcess[str]:
    """What ci/install_chrome.sh picks on a machine whose uname says ``system``/``machine`` (a stand-in uname)."""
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
def test_the_chrome_installer_picks_the_build_for_this_machine(
    tmp_path: Path, system: str, machine: str, platform: str
) -> None:
    done = _detected(tmp_path, system, machine)
    assert (done.returncode, done.stdout) == (0, f"{platform}\n")


@pytest.mark.parametrize(("system", "machine"), [("Darwin", "x86_64"), ("Linux", "aarch64"), ("MINGW64_NT", "x86_64")])
def test_the_chrome_installer_refuses_a_machine_with_no_pinned_build(tmp_path: Path, system: str, machine: str) -> None:
    done = _detected(tmp_path, system, machine)
    assert done.returncode != 0
    assert f"no pinned Chrome build for {system}/{machine}" in done.stderr


# --- where the gate runs it ------------------------------------------------------------------------------------------


def test_the_installer_and_the_driver_know_the_same_platform_builds() -> None:
    # Delta 1, A5: two lists, one in shell and one in Python; a third platform in one alone is a gate that can't run.
    installer = INSTALLER.read_text(encoding="utf-8")
    assert set(re.findall(r"\$(CHROME_\w+_BIN)", installer)) == set(chrome.PLATFORM_BIN.values())
    # Delta 2, N2: each arm of the platform case, however it is laid out, names exactly one driver build.
    block = installer[
        installer.index('case "$platform" in') : installer.index("esac", installer.index('case "$platform"'))
    ]
    named = re.split(r"^\s*\*\)", block, flags=re.MULTILINE)[0]  # up to the fallback arm (delta 4, N1)
    head, *arms = re.split(r"^\s*[a-z0-9_-]+\)", named, flags=re.MULTILINE)
    assert head.strip() == 'case "$platform" in'  # delta 3, F2: an arm the parse can't read joins no arm unseen
    bins = [re.findall(r"\$(CHROME_\w+_BIN)", arm) for arm in arms]
    assert sorted(b for found in bins for b in found) == sorted(chrome.PLATFORM_BIN.values())
    assert all(len(found) == 1 for found in bins)


def test_the_gate_checks_chrome_before_the_tests_and_switches_its_page_tests_on() -> None:
    gate = (ROOT / "scripts" / "prepush.sh").read_text(encoding="utf-8")
    assert gate.index('"$PY" scripts/chrome.py') < gate.index('step "tests, every tier')
    assert "MAXIM_OVERDRIVE_CHROME=1 MAXIM_OVERDRIVE_GODOT=1 MAXIM_OVERDRIVE_ALL_TIERS=1" in gate
    pages = ROOT / "spikes" / "specgen1c" / "tests" / "test_specgen1c_pages_chrome.py"
    assert 'os.environ.get("MAXIM_OVERDRIVE_CHROME")' in pages.read_text(encoding="utf-8")


def test_every_job_that_runs_the_gate_installs_the_pinned_chrome_first() -> None:
    for workflow, job in (("test.yml", "prepush"), ("drift.yml", "drift"), ("nightly.yml", "nightly")):
        steps = yaml.safe_load((ROOT / ".github" / "workflows" / workflow).read_text())["jobs"][job]["steps"]
        names = [s.get("name") for s in steps]
        # CI, ubuntu-26.04: without the AppArmor step every page test exits -5 (PR #174's first run)
        assert names.index("Install Chrome") < names.index("Let Chrome's sandbox start") < names.index("Gate"), workflow
        assert steps[names.index("Let Chrome's sandbox start")]["run"] == 'ci/chrome_apparmor.sh install "$CHROME"'
        install = steps[names.index("Install Chrome")]["run"]
        assert (
            install
            == 'chrome="$(ci/install_chrome.sh "$RUNNER_TEMP/chrome")" && echo "CHROME=$chrome" >> "$GITHUB_ENV"'
        )


def _install(tmp_path: Path, *, digest_ok: bool = True, said: str = WANT, fetched: bool = True) -> tuple[Any, Path]:
    """ci/install_chrome.sh, copied beside a pin file for a zip built here, run with a stand-in curl that copies that
    zip (or fails): the installer's own refusals, with no download."""
    ci, zipped, dest = tmp_path / "ci", tmp_path / "chrome.zip", tmp_path / "dest"
    ci.mkdir()
    with zipfile.ZipFile(zipped, "w") as z:
        info = zipfile.ZipInfo("chrome-headless-shell-mac-arm64/chrome-headless-shell")
        info.external_attr = 0o755 << 16  # executable, as Google's zip holds it
        z.writestr(info, f"#!/bin/sh\necho '{said}'\n")
    digest = hashlib.sha256(zipped.read_bytes()).hexdigest() if digest_ok else "0" * 64
    pins = (INSTALLER.parent / "chrome.env").read_text(encoding="utf-8")
    (ci / "chrome.env").write_text(
        re.sub(r"CHROME_MACOS_ARM64_SHA256=\S+", f"CHROME_MACOS_ARM64_SHA256={digest}", pins)
    )
    (ci / "install_chrome.sh").write_text(INSTALLER.read_text(encoding="utf-8"), encoding="utf-8")
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    curl = bin_dir / "curl"  # takes "-o <file>" and copies the zip there, or fails as a refused download does
    copy = f'cp "{zipped}" "$2"' if fetched else "echo partial > \"$2\"; echo 'curl: (22) 404' >&2; exit 22"
    body = f'while [ "$1" != -o ]; do shift; done; {copy}'  # a failed fetch leaves a partial file, as curl's can
    curl.write_text(f"#!/bin/sh\n{body}\n")
    curl.chmod(0o755)
    env = {"PATH": f"{bin_dir}{os.pathsep}/usr/bin{os.pathsep}/bin"}
    argv = ["bash", str(ci / "install_chrome.sh"), str(dest), "macos-arm64"]
    return subprocess.run(argv, env=env, capture_output=True, text=True, check=False), dest


APPARMOR = ROOT / "ci" / "chrome_apparmor.sh"


def _apparmor(tmp_path: Path, *args: str, restricted: str | None = "1") -> tuple[Any, Path]:
    """ci/chrome_apparmor.sh against a sysctl file written here (or none), with a stand-in sudo that runs its command
    and a stand-in apparmor_parser that records its argv: the profile's text and when it loads, with no root."""
    bin_dir, profiles = tmp_path / "bin", tmp_path / "apparmor.d"
    bin_dir.mkdir()
    profiles.mkdir()
    for name, body in (("sudo", '"$@"'), ("apparmor_parser", f'echo "$@" > "{tmp_path}/parsed"')):
        (bin_dir / name).write_text(f"#!/bin/sh\n{body}\n")
        (bin_dir / name).chmod(0o755)
    sysctl = tmp_path / "restrict_userns"
    if restricted is not None:
        sysctl.write_text(restricted + "\n")
    env = {
        "PATH": f"{bin_dir}{os.pathsep}/usr/bin{os.pathsep}/bin",
        "CHROME_APPARMOR_SYSCTL": str(sysctl),
        "CHROME_APPARMOR_DIR": str(profiles),
    }
    return subprocess.run(
        ["bash", str(APPARMOR), *args], env=env, capture_output=True, text=True, check=False
    ), profiles


def test_the_apparmor_profile_lets_only_the_pinned_binary_have_a_user_namespace(tmp_path: Path) -> None:
    # CI, ubuntu-26.04: Chrome's sandbox exited -5 on AppArmor's user-namespace restriction (PR #174's first run).
    binary = tmp_path / "chrome-headless-shell"
    binary.write_text("#!/bin/sh\n")
    binary.chmod(0o755)
    done, profiles = _apparmor(tmp_path, "install", str(binary))
    assert done.returncode == 0, done.stderr
    text = (profiles / "overdrive-chrome").read_text()
    assert f'profile overdrive-chrome "{binary}" flags=(unconfined) {{' in text
    assert text.count("userns,") == 1
    assert (tmp_path / "parsed").read_text().split() == ["-r", str(profiles / "overdrive-chrome")]
    (tmp_path / "printed").mkdir()  # a second run, beside the first's stand-ins
    printed, _ = _apparmor(tmp_path / "printed", "profile", str(binary))
    assert printed.stdout == text


@pytest.mark.parametrize("restricted", [None, "0"])
def test_the_apparmor_step_does_nothing_where_namespaces_are_not_restricted(
    tmp_path: Path, restricted: str | None
) -> None:
    done, profiles = _apparmor(tmp_path, "install", "/opt/chrome", restricted=restricted)
    assert done.returncode == 0, done.stderr
    assert "nothing to do" in done.stdout
    assert not any(profiles.iterdir())
    assert not (tmp_path / "parsed").exists()


@pytest.mark.parametrize(
    ("args", "said"),
    [
        (("install", "chrome"), "must be an absolute path"),
        (("profile", '/opt/a"b'), "can't be written into a profile"),
        (("install", "/opt/no-such-chrome"), "not an executable"),
        (("load", "/opt/chrome"), "usage"),
        (("profile",), "usage"),
    ],
)
def test_the_apparmor_step_refuses_what_it_cannot_write_safely(
    tmp_path: Path, args: tuple[str, ...], said: str
) -> None:
    done, profiles = _apparmor(tmp_path, *args)
    assert done.returncode == 2
    assert said in done.stderr
    assert not any(profiles.iterdir())


def test_the_chrome_installer_installs_the_pinned_zip_and_prints_its_binary(tmp_path: Path) -> None:
    done, dest = _install(tmp_path)
    assert (done.returncode, done.stdout) == (0, f"{dest}/{PINNED['CHROME_MACOS_ARM64_BIN']}\n")
    assert not (dest / "chrome-headless-shell-mac-arm64.zip").exists()  # the zip is removed once unpacked


@pytest.mark.parametrize(
    ("kwargs", "match"),
    [
        ({"digest_ok": False}, "the download's SHA-256 is not the pinned 0000"),
        ({"said": "Google Chrome for Testing 1.2.3.4"}, "installed Chrome reports 'Google Chrome for Testing 1.2.3.4'"),
        ({"fetched": False}, "curl: (22) 404"),
    ],
)
def test_the_chrome_installer_refuses_a_download_that_isnt_the_pin(
    tmp_path: Path, kwargs: dict[str, Any], match: str
) -> None:
    done, dest = _install(tmp_path, **kwargs)
    assert done.returncode != 0
    assert match in done.stderr
    assert done.stdout == ""  # no binary path for a caller to take
    assert not (dest / "chrome-headless-shell-mac-arm64.zip").exists()  # a refused zip is never left to unpack
