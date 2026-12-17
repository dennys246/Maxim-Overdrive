"""The host side of a stage 1c call (plan step 2; O157 (4)): the connection to llama-server and the clock a call's
wall time is read from. Wall time is M9's cost only; nothing scored reads it.

The clock is a parameter: ``call`` takes it, and tests pass a fake one. Only ``wall_clock``, the real clock the
runners hand in, reads time, and the determinism scan exempts that one function by name, not this module (unlike
stage 1b's ``serve.py``), so a clock read anywhere else here is still caught. The endpoint is held in memory only.
"""

from __future__ import annotations

import http.client
import json
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable, Iterator, Mapping
from contextlib import contextmanager
from typing import Any

from specgen1c.calls import Call, CallFailed, from_answer, read_json

Clock = Callable[[], float]
CHAT = "/v1/chat/completions"


class EndpointRefused(ValueError):
    """An endpoint that isn't an http(s) URL with a host and a numeric port: the operator's, not the server's."""


def check_endpoint(endpoint: str) -> None:
    """Refuses a mistyped endpoint before any connection, so it is never read as the server failing (replay delta 2,
    Exec NIT-1); every runner checks its ``--endpoint`` here."""
    try:
        parts = urllib.parse.urlsplit(endpoint)  # raises on a broken IPv6 bracket (review TD-3)
        port_ok = parts.port is None or parts.port > 0
    except ValueError:
        parts, port_ok = urllib.parse.urlsplit(""), False  # a port that isn't a number, or no URL: refused below
    spaced = any(ch.isspace() or not ch.isprintable() for ch in endpoint)  # a host with a space (review TD-8)
    if spaced or parts.scheme not in ("http", "https") or not parts.hostname or not port_ok:
        raise EndpointRefused(f"--endpoint is an http(s) URL with a host and a numeric port, not {endpoint!r}")


class Connection:
    """A llama-server's OpenAI-compatible endpoint: its ``/props`` and one POST, answered as (status, bytes)."""

    def __init__(self, endpoint: str, timeout_s: float = 1800.0) -> None:
        self._base = endpoint.rstrip("/")
        self._timeout = timeout_s
        # No proxy, whatever HTTP_PROXY or the system says: the server is on this machine or the tailnet (review D N1)
        self._open = urllib.request.build_opener(urllib.request.ProxyHandler({})).open

    def props(self) -> object:
        """The server's ``/props`` as JSON, unchecked: ``engine.check_server`` holds it to a configuration."""
        with _server_io(), self._open(self._base + "/props", timeout=self._timeout) as r:
            return read_json(r.read())  # CallFailed, never a traceback, on an answer that isn't JSON (delta W-2)

    def post(self, path: str, data: bytes) -> tuple[int, bytes]:
        req = urllib.request.Request(self._base + path, data=data, headers={"Content-Type": "application/json"})
        with _server_io():
            try:
                with self._open(req, timeout=self._timeout) as r:
                    return r.status, r.read()
            except urllib.error.HTTPError as exc:
                with exc:  # the error's response holds the connection; close it on every path
                    return exc.code, exc.read()


@contextmanager
def _server_io() -> Iterator[None]:
    """Every fault on the connection, as ``CallFailed``: refused, unreachable, reset, timed out, a broken answer. The
    connection is the one place server I/O happens, so a caller never sorts the server's faults from its own by
    exception type (delta 3, D3-2: a host unreachable mid-reply is an ``OSError`` that isn't a local file's)."""
    try:
        yield
    except (OSError, http.client.HTTPException) as exc:
        raise CallFailed(f"{type(exc).__name__}: {exc}") from exc


Post = Callable[[str, bytes], tuple[int, bytes]]


def call(post: Post, body: Mapping[str, Any], *, clock: Clock) -> Call:
    """One request, sent as stage 1's client sends it (``generate.Server.chat``: ``json.dumps`` of the body, UTF-8),
    and its answer as a ``Call``; the wall time is the clock's reading after it less the one before."""
    data = json.dumps(body).encode("utf-8")
    started = clock()
    status, raw = post(CHAT, data)
    wall_s = clock() - started
    return from_answer(status, raw, messages=body["messages"], seed=body["seed"], wall_s=wall_s)


def wall_clock() -> float:  # pragma: no cover - the real clock: tests pass a fake one (review A-8)
    """The real clock: monotonic seconds. The one function here the determinism scan exempts."""
    import time  # noqa: PLC0415 - held inside the one exempt function, so the scan sees every other line of the module

    return time.monotonic()
