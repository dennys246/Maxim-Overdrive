"""The pinned headless Chrome (O198), driven over its DevTools protocol, so tests run the pages they build.

Stage 1c's label page and panel page are scripts in a browser: their guards (storage, resume, the strip's scale,
x-ray) hold only if the page runs. The gate runs them in Chrome for Testing's headless shell at the version
``ci/chrome.env`` pins, with WebGL in software (SwiftShader), so no GPU is needed.

- **The binary** is ``$CHROME``, else the default install ``~/.cache/maxim-overdrive/chrome/<version>/`` that
  ``ci/install_chrome.sh`` writes. Any other version is refused.
- **The protocol** runs over a pair of pipes (``--remote-debugging-pipe``: commands in on fd 3, replies out on fd 4,
  each message ending in a NUL), so nothing listens on a port and no file is polled. ``sh`` maps the child's stdin and
  stdout onto those descriptors, because Python can't place a pipe at a chosen descriptor without ``preexec_fn``.
- **Every wait has a deadline** and none sleeps: a reply is read with ``select`` until the deadline, and a page
  condition is awaited inside the page (``Tab.until``), not polled from here.
- **Chrome's files** (its profile, HOME and temporary files) live in a work directory the caller owns, a test's
  ``tmp_path``. Chrome is never started with ``--no-sandbox``.

Run: ``python scripts/chrome.py`` checks the binary and its version (exit 1, naming what's wrong); the gate runs it.
"""

from __future__ import annotations

import contextlib
import json
import os
import re
import selectors
import subprocess
import sys
import time
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from types import TracebackType
from typing import IO, Any

ROOT = Path(__file__).resolve().parents[1]
PINS = ROOT / "ci" / "chrome.env"
TIMEOUT_S = 30.0
PLATFORM_BIN = {"darwin": "CHROME_MACOS_ARM64_BIN", "linux": "CHROME_LINUX_X86_64_BIN"}
FLAGS = (
    "--headless",
    "--remote-debugging-pipe",
    "--use-angle=swiftshader",
    "--enable-unsafe-swiftshader",
    "--no-first-run",
    "--no-default-browser-check",
    "--allow-file-access-from-files",
)
_EXEC = 'exec "$0" "$@" 3<&0 4>&1 0</dev/null 1>/dev/null'  # stdin -> fd 3, stdout -> fd 4


class ChromeError(Exception):
    """Chrome is missing, at another version, failed, broke the protocol, or a page threw or timed out."""


def pins(text: str | None = None) -> dict[str, str]:
    """``ci/chrome.env``'s ``KEY=value`` lines."""
    raw = PINS.read_text(encoding="utf-8") if text is None else text
    return {m[1]: m[2] for m in re.finditer(r"^([A-Z0-9_]+)=(\S+)$", raw, re.MULTILINE)}


def default_binary(pinned: Mapping[str, str], platform: str, home: Path) -> Path:
    """Where ``ci/install_chrome.sh`` puts the pinned build on a session's machine, under its ``home``."""
    key = PLATFORM_BIN.get(platform)
    if key is None:
        raise ChromeError(f"no pinned Chrome build for {platform}")
    base = home / ".cache" / "maxim-overdrive" / "chrome"
    return base / pinned["CHROME_VERSION"] / pinned[key]


def find(env: Mapping[str, str], pinned: Mapping[str, str], platform: str = sys.platform) -> Path:
    """``$CHROME``, else the default install under ``$HOME``; refused if it isn't a file."""
    if not (env.get("CHROME") or env.get("HOME")):
        raise ChromeError("neither CHROME nor HOME is set: set CHROME to the pinned build")
    binary = Path(env["CHROME"]) if env.get("CHROME") else default_binary(pinned, platform, Path(env["HOME"]))
    if not binary.is_file():
        raise ChromeError(
            f"no Chrome at {binary}: install the pinned build with "
            f'ci/install_chrome.sh "$HOME/.cache/maxim-overdrive/chrome/{pinned["CHROME_VERSION"]}", or set CHROME'
        )
    return binary


def check_version(binary: Path, pinned: Mapping[str, str], env: Mapping[str, str]) -> str:
    """The binary's ``--version``, refused unless it is the pinned build."""
    done = subprocess.run(
        [str(binary), "--version"], env=dict(env), capture_output=True, text=True, timeout=TIMEOUT_S, check=False
    )
    said = done.stdout.strip()
    want = f"Google Chrome for Testing {pinned['CHROME_VERSION']}"
    if done.returncode != 0 or said != want:
        raise ChromeError(f"{binary} reports {said!r} (exit {done.returncode}), not {want!r} (ci/chrome.env)")
    return said


def child_env(workdir: Path) -> dict[str, str]:
    """Chrome's environment: its HOME and temporary files inside the caller's work directory, and PATH."""
    home, tmp = workdir / "home", workdir / "tmp"
    home.mkdir(parents=True, exist_ok=True)
    tmp.mkdir(parents=True, exist_ok=True)
    return {"HOME": str(home), "TMPDIR": str(tmp), "PATH": os.environ.get("PATH", "/usr/bin:/bin")}


@dataclass
class Tab:
    """One page in the browser: evaluate in it, await a condition in it, and see what it threw."""

    browser: Browser
    session: str
    errors: list[str] = field(default_factory=list)

    def evaluate(self, expression: str, timeout_s: float = TIMEOUT_S) -> Any:
        """The expression's value (JSON), awaited if it is a promise; a thrown error is a ChromeError."""
        params = {"expression": expression, "returnByValue": True, "awaitPromise": True}
        reply = self.browser.call("Runtime.evaluate", params, session=self.session, timeout_s=timeout_s)
        if "exceptionDetails" in reply:
            detail = reply["exceptionDetails"]
            text = detail.get("exception", {}).get("description") or detail.get("text")
            raise ChromeError(f"the page threw evaluating {expression[:80]!r}: {text}")
        return reply.get("result", {}).get("value")

    def until(self, condition: str, timeout_s: float = TIMEOUT_S) -> None:
        """Await, inside the page, a frame where ``condition`` is truthy; refused at the deadline."""
        ms = int(timeout_s * 1000)
        expression = (
            "new Promise((ok, no) => { const end = performance.now() + " + str(ms) + ";"
            " const step = () => { let v; try { v = (" + condition + "); } catch (e) { no(e); return; }"
            " if (v) ok(true); else if (performance.now() > end) no(new Error('timed out'));"
            " else requestAnimationFrame(step); }; step(); })"
        )
        self.evaluate(expression, timeout_s=timeout_s + 5)


class Browser:
    """A headless Chrome over its DevTools pipe: ``with Browser(binary, workdir) as b: tab = b.open(path)``."""

    def __init__(self, binary: Path, workdir: Path) -> None:
        self._binary, self._workdir = binary, workdir
        self._proc: subprocess.Popen[bytes] | None = None
        self._buffer = b""
        self._next = 0
        self._tabs: dict[str, Tab] = {}

    def __enter__(self) -> Browser:
        argv = ["/bin/sh", "-c", _EXEC, str(self._binary), *FLAGS, f"--user-data-dir={self._workdir / 'profile'}"]
        self._proc = subprocess.Popen(  # the pinned binary, a fixed argv
            argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=0,
            env=child_env(self._workdir),
        )  # fmt: skip
        return self

    def __exit__(self, kind: type[BaseException] | None, exc: BaseException | None, tb: TracebackType | None) -> None:
        proc = self._proc
        if proc is None:
            return
        with contextlib.suppress(ChromeError, OSError):  # already gone: the wait below reports nothing more to do
            self._send("Browser.close", {}, None)
        try:
            proc.wait(timeout=TIMEOUT_S)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
        finally:
            for pipe in (proc.stdin, proc.stdout):
                if pipe is not None:
                    pipe.close()

    def open(self, page: Path) -> Tab:
        """A new tab showing ``page`` (a file), once its load event has fired."""
        target = self.call("Target.createTarget", {"url": "about:blank"})["targetId"]
        session = self.call("Target.attachToTarget", {"targetId": target, "flatten": True})["sessionId"]
        tab = self._tabs[session] = Tab(self, session)
        for method in ("Page.enable", "Runtime.enable"):
            self.call(method, {}, session=session)
        self.call("Page.navigate", {"url": page.resolve().as_uri()}, session=session)
        self._await_event("Page.loadEventFired", session)
        return tab

    def call(
        self, method: str, params: Mapping[str, Any], *, session: str | None = None, timeout_s: float = TIMEOUT_S
    ) -> dict[str, Any]:
        """Send one command and return its result; an error reply is a ChromeError."""
        ident = self._send(method, params, session)
        deadline = time.monotonic() + timeout_s
        while True:
            message = self._read(deadline)
            if message.get("id") == ident:
                if "error" in message:
                    raise ChromeError(f"{method}: {message['error'].get('message')}")
                result: dict[str, Any] = message.get("result", {})
                return result

    def _send(self, method: str, params: Mapping[str, Any], session: str | None) -> int:
        proc = self._started()
        self._next += 1
        message: dict[str, Any] = {"id": self._next, "method": method, "params": dict(params)}
        if session is not None:
            message["sessionId"] = session
        stdin: IO[bytes] = proc.stdin  # type: ignore[assignment]  # set: Popen(stdin=PIPE)
        left = memoryview(json.dumps(message).encode() + b"\0")
        while left:  # unbuffered (bufsize=0), so a write may take part of the message
            left = left[stdin.write(left) :]
        return self._next

    def _await_event(self, method: str, session: str, timeout_s: float = TIMEOUT_S) -> None:
        deadline = time.monotonic() + timeout_s
        while True:
            message = self._read(deadline)
            if message.get("method") == method and message.get("sessionId") == session:
                return

    def _read(self, deadline: float) -> dict[str, Any]:
        """The next message, noting any exception a page threw on the way."""
        while b"\0" not in self._buffer:
            self._buffer += self._chunk(deadline)
        raw, self._buffer = self._buffer.split(b"\0", 1)
        message: dict[str, Any] = json.loads(raw)
        if message.get("method") == "Runtime.exceptionThrown" and message.get("sessionId") in self._tabs:
            detail = message["params"]["exceptionDetails"]
            text = detail.get("exception", {}).get("description") or detail.get("text")
            self._tabs[message["sessionId"]].errors.append(str(text))
        return message

    def _chunk(self, deadline: float) -> bytes:
        stdout: IO[bytes] = self._started().stdout  # type: ignore[assignment]  # set: Popen(stdout=PIPE)
        with selectors.DefaultSelector() as sel:
            sel.register(stdout, selectors.EVENT_READ)
            if not sel.select(max(0.0, deadline - time.monotonic())):
                raise ChromeError("Chrome sent no reply before the deadline")
        chunk = os.read(stdout.fileno(), 1 << 16)
        if not chunk:
            raise ChromeError(f"Chrome closed its DevTools pipe (exit {self._started().poll()})")
        return chunk

    def _started(self) -> subprocess.Popen[bytes]:
        if self._proc is None:
            raise ChromeError("the browser isn't started: use it as a context manager")
        return self._proc


def main(argv: list[str] | None = None) -> int:
    del argv
    pinned = pins()
    try:
        binary = find(os.environ, pinned)
        said = check_version(binary, pinned, {"PATH": os.environ.get("PATH", "/usr/bin:/bin")})
    except ChromeError as exc:
        print(f"chrome: refused: {exc}", file=sys.stderr)
        return 1
    print(f"chrome: {said} at {binary}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
