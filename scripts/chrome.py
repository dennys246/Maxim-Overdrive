"""The pinned headless Chrome (O198), driven over its DevTools protocol, so tests run the pages they build.

Stage 1c's label page and panel page are scripts in a browser: their guards (storage, resume, the strip's scale,
x-ray) hold only if the page runs. The gate runs them in Chrome for Testing's headless shell at the version
``ci/chrome.env`` pins, with WebGL in software (SwiftShader), so no GPU is needed.

- **The binary** is ``$CHROME``, else the default install ``~/.cache/maxim-overdrive/chrome/<version>/`` that
  ``ci/install_chrome.sh`` writes. Any other version is refused.
- **The protocol** runs over a pair of pipes (``--remote-debugging-pipe``: commands in on fd 3, replies out on fd 4,
  each message ending in a NUL), so nothing listens on a port and no file is polled. ``sh`` maps the child's stdin and
  stdout onto those descriptors, because Python can't place a pipe at a chosen descriptor without ``preexec_fn``.
- **Every wait has a deadline** and none sleeps: each message is read with ``select`` against the deadline, which
  is checked before every message too, so a stream of events can't hold a wait open; a page condition is awaited
  inside the page (``Tab.until``), not polled from here.
- **A page's errors** are what it throws, what it logs with ``console.error`` or ``console.assert``, and the errors
  Chrome logs for it (WebGL's among them): ``Tab.settled_errors`` reads them after the page has drawn its frames.
- **Chrome's files** (its profile, HOME and temporary files) live in a work directory the caller owns, a test's
  ``tmp_path``, and its stderr goes to ``chrome.stderr`` there. Chrome is never started with ``--no-sandbox``, with
  a debugging port, or with file access across files.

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
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from types import TracebackType
from typing import IO, Any, cast

ROOT = Path(__file__).resolve().parents[1]
PINS = ROOT / "ci" / "chrome.env"
# A hang detector, not a speed bar: five times the slowest page load measured, 60 s (the panel page, with this Mac at
# load 65 to 164 on 8 cores; review round 1, lanes S1). Looked up when called, so a test may shorten it. Its cost:
# a hung Chrome holds a test up to twice this (the call, then the exit's wait) before the kill.
TIMEOUT_S = 300.0
MAX_MESSAGE = 64 << 20  # bytes: the largest message the driver takes; a reply is kilobytes
PINNED_KEYS = ("CHROME_VERSION", "CHROME_RELEASE_URL")
PLATFORM_BIN = {"darwin": "CHROME_MACOS_ARM64_BIN", "linux": "CHROME_LINUX_X86_64_BIN"}
FLAGS = (
    "--headless",
    "--remote-debugging-pipe",
    "--use-angle=swiftshader",
    "--enable-unsafe-swiftshader",
    "--no-first-run",
    "--no-default-browser-check",
)
_EXEC = 'exec "$0" "$@" 3<&0 4>&1 0</dev/null 1>/dev/null'  # stdin -> fd 3, stdout -> fd 4


class ChromeError(Exception):
    """Chrome is missing, at another version, failed, broke the protocol, or a page threw or timed out."""


def pins(text: str | None = None) -> dict[str, str]:
    """``ci/chrome.env``'s ``KEY=value`` lines, every other line a comment or blank; refused if a line is neither or
    a pin the driver needs is missing."""
    raw = PINS.read_text(encoding="utf-8") if text is None else text
    found: dict[str, str] = {}
    for n, line in enumerate(raw.splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        m = re.fullmatch(r"([A-Z0-9_]+)=(\S+)", line)
        if m is None:
            raise ChromeError(f"ci/chrome.env line {n} isn't KEY=value: {line[:80]!r}")
        found[m[1]] = m[2]
    missing = [k for k in (*PINNED_KEYS, *PLATFORM_BIN.values()) if k not in found]
    if missing:
        raise ChromeError(f"ci/chrome.env lacks {', '.join(missing)}")
    return found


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
    try:
        done = subprocess.run(
            [str(binary), "--version"], env=dict(env), capture_output=True, text=True, timeout=TIMEOUT_S, check=False
        )
    except subprocess.TimeoutExpired as exc:
        raise ChromeError(f"{binary} --version didn't finish in {TIMEOUT_S} s") from exc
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
    """One page in the browser: evaluate in it, await a condition in it, and see what went wrong in it."""

    browser: Browser
    session: str
    errors: list[str] = field(default_factory=list)

    def evaluate(self, expression: str, timeout_s: float | None = None) -> Any:
        """The expression's value (JSON), awaited if it is a promise; a thrown error is a ChromeError."""
        params = {"expression": expression, "returnByValue": True, "awaitPromise": True}
        reply = self.browser.call("Runtime.evaluate", params, session=self.session, timeout_s=timeout_s)
        if "exceptionDetails" in reply:
            raise ChromeError(f"the page threw evaluating {expression[:80]!r}: {_thrown(reply['exceptionDetails'])}")
        return reply.get("result", {}).get("value")

    def until(self, condition: str, timeout_s: float | None = None) -> None:
        """Await, inside the page, a frame where ``condition`` is truthy; refused at the deadline."""
        limit = TIMEOUT_S if timeout_s is None else timeout_s
        expression = (
            "new Promise((ok, no) => { const end = performance.now() + " + str(int(limit * 1000)) + ";"
            " const step = () => { let v; try { v = (" + condition + "); } catch (e) { no(e); return; }"
            " if (v) ok(true); else if (performance.now() > end) no(new Error('timed out'));"
            " else requestAnimationFrame(step); }; step(); })"
        )
        self.evaluate(expression, timeout_s=limit + 5)

    def settled_errors(self) -> list[str]:
        """Every error so far, read after the page has drawn two more frames, so a late one is not missed."""
        self.evaluate("new Promise(ok => requestAnimationFrame(() => requestAnimationFrame(() => ok(true))))")
        return list(self.errors)


def _thrown(detail: Mapping[str, Any]) -> str:
    return str(detail.get("exception", {}).get("description") or detail.get("text"))


def _page_error(message: Mapping[str, Any]) -> str | None:
    """The error a DevTools event reports for its page, or None: a throw, a console error or assert, or an error
    Chrome logged (WebGL's among them)."""
    method, params = message.get("method"), message.get("params", {})
    if method == "Runtime.exceptionThrown":
        return _thrown(params["exceptionDetails"])
    if method == "Runtime.consoleAPICalled" and params.get("type") in {"error", "assert"}:
        return (
            "console."
            + str(params["type"])
            + ": "
            + " ".join(str(a.get("value", a.get("description"))) for a in params.get("args", []))
        )
    if method == "Log.entryAdded" and params.get("entry", {}).get("level") == "error":
        return "log: " + str(params["entry"].get("text"))
    return None


class Browser:
    """A headless Chrome over its DevTools pipe: ``with Browser(binary, workdir) as b: tab = b.open(path)``."""

    def __init__(self, binary: Path, workdir: Path) -> None:
        self._binary, self._workdir = binary, workdir
        self._proc: subprocess.Popen[bytes] | None = None
        self._pipes: tuple[IO[bytes], IO[bytes]] | None = None  # to Chrome, from Chrome
        self._buffer = b""
        self._next = 0
        self._tabs: dict[str, Tab] = {}

    def __enter__(self) -> Browser:
        argv = ["/bin/sh", "-c", _EXEC, str(self._binary), *FLAGS, f"--user-data-dir={self._workdir / 'profile'}"]
        env = child_env(self._workdir)
        with (self._workdir / "chrome.stderr").open("wb") as stderr:
            self._proc = subprocess.Popen(  # the pinned binary, a fixed argv
                argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=stderr, bufsize=0, env=env
            )
        self._pipes = (cast("IO[bytes]", self._proc.stdin), cast("IO[bytes]", self._proc.stdout))  # both PIPE
        os.set_blocking(self._pipes[0].fileno(), False)  # a write takes what fits, so its deadline holds
        return self

    def __exit__(self, kind: type[BaseException] | None, exc: BaseException | None, tb: TracebackType | None) -> None:
        if self._proc is None or self._pipes is None:
            return
        with contextlib.suppress(ChromeError, OSError):  # already gone: the wait below reports nothing more to do
            self._send("Browser.close", {}, None)
        try:
            self._proc.wait(timeout=TIMEOUT_S)
        except subprocess.TimeoutExpired:
            self._proc.kill()
            self._proc.wait()
        finally:
            for pipe in self._pipes:
                pipe.close()

    def open(self, page: Path) -> Tab:
        """A new tab showing ``page`` (a file), once its load event has fired."""
        target = self.call("Target.createTarget", {"url": "about:blank"})["targetId"]
        session = self.call("Target.attachToTarget", {"targetId": target, "flatten": True})["sessionId"]
        tab = self._tabs[session] = Tab(self, session)
        for method in ("Page.enable", "Runtime.enable", "Log.enable"):
            self.call(method, {}, session=session)
        self.call("Page.navigate", {"url": page.resolve().as_uri()}, session=session)
        self._await(lambda m: m.get("method") == "Page.loadEventFired" and m.get("sessionId") == session, None)
        return tab

    def call(
        self, method: str, params: Mapping[str, Any], *, session: str | None = None, timeout_s: float | None = None
    ) -> dict[str, Any]:
        """Send one command and return its result; an error reply is a ChromeError."""
        ident = self._send(method, params, session)
        message = self._await(lambda m: m.get("id") == ident, timeout_s)
        if "error" in message:
            raise ChromeError(f"{method}: {message['error'].get('message')}")
        result: dict[str, Any] = message.get("result", {})
        return result

    def _send(self, method: str, params: Mapping[str, Any], session: str | None) -> int:
        to_chrome = self._started()[1]
        self._next += 1
        message: dict[str, Any] = {"id": self._next, "method": method, "params": dict(params)}
        if session is not None:
            message["sessionId"] = session
        left = memoryview(json.dumps(message).encode() + b"\0")
        deadline = time.monotonic() + TIMEOUT_S
        with selectors.DefaultSelector() as sel:
            sel.register(to_chrome, selectors.EVENT_WRITE)
            while left:  # unbuffered (bufsize=0), so a write may take part of the message
                if not sel.select(max(0.0, deadline - time.monotonic())):
                    raise ChromeError("Chrome took no input before the deadline")
                try:
                    left = left[to_chrome.write(left) or 0 :]  # None: the pipe filled since select
                except BrokenPipeError as exc:
                    raise ChromeError(
                        f"Chrome closed its DevTools pipe (exit {self._exit_code()}): {self._said()}"
                    ) from exc
        return self._next

    def _await(self, wanted: Callable[[dict[str, Any]], bool], timeout_s: float | None) -> dict[str, Any]:
        """The first message ``wanted`` accepts, before the deadline, noting each page's errors on the way."""
        deadline = time.monotonic() + (TIMEOUT_S if timeout_s is None else timeout_s)
        while True:
            message = self._read(deadline)
            error = _page_error(message)
            if error is not None and message.get("sessionId") in self._tabs:
                self._tabs[message["sessionId"]].errors.append(error)
            if wanted(message):
                return message

    def _read(self, deadline: float) -> dict[str, Any]:
        """The next message, refused past the deadline even while Chrome keeps sending: events, or a trickle."""
        while True:
            if time.monotonic() > deadline:
                raise ChromeError("Chrome sent no reply before the deadline, though it kept sending")
            if b"\0" in self._buffer:
                break
            if len(self._buffer) > MAX_MESSAGE:
                raise ChromeError(f"Chrome sent over {MAX_MESSAGE} bytes with no message end")
            self._buffer += self._chunk(deadline)
        raw, self._buffer = self._buffer.split(b"\0", 1)
        try:
            message = json.loads(raw)
        except ValueError as exc:  # JSONDecodeError and UnicodeDecodeError both
            raise ChromeError(f"Chrome sent a message that isn't JSON: {raw[:80]!r}") from exc
        if not isinstance(message, dict):
            raise ChromeError(f"Chrome sent a message that isn't an object: {raw[:80]!r}")
        return message

    def _chunk(self, deadline: float) -> bytes:
        from_chrome = self._started()[2]
        with selectors.DefaultSelector() as sel:
            sel.register(from_chrome, selectors.EVENT_READ)
            if not sel.select(max(0.0, deadline - time.monotonic())):
                raise ChromeError("Chrome sent no reply before the deadline")
        chunk = os.read(from_chrome.fileno(), 1 << 16)
        if not chunk:
            raise ChromeError(f"Chrome closed its DevTools pipe (exit {self._exit_code()}): {self._said()}")
        return chunk

    def _exit_code(self) -> int | None:
        """Chrome's exit code once its pipe has ended: its process may end a moment later (delta 4, P0), so this
        waits for it, as long as any other wait; ``None`` if it outlives that."""
        try:
            return self._started()[0].wait(timeout=TIMEOUT_S)
        except subprocess.TimeoutExpired:
            return None

    def _said(self) -> str:
        """The end of Chrome's stderr, which says why it stopped."""
        text = (self._workdir / "chrome.stderr").read_text(encoding="utf-8", errors="replace")
        return text[-400:].strip() or "(nothing on stderr)"

    def _started(self) -> tuple[subprocess.Popen[bytes], IO[bytes], IO[bytes]]:
        """The running process and its two pipes (to Chrome, from Chrome); one check for every use of them."""
        if self._proc is None or self._pipes is None:
            raise ChromeError("the browser isn't started: use it as a context manager")
        return (self._proc, *self._pipes)


def main(argv: list[str] | None = None) -> int:
    del argv
    try:
        pinned = pins()
        binary = find(os.environ, pinned)
        said = check_version(binary, pinned, {"PATH": os.environ.get("PATH", "/usr/bin:/bin")})
    except ChromeError as exc:
        print(f"chrome: refused: {exc}", file=sys.stderr)
        return 1
    print(f"chrome: {said} at {binary}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
