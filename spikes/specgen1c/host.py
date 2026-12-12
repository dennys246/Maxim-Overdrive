"""The host side of a stage 1c call (plan step 2; O157 (4)): the connection to llama-server and the clock a call's
wall time is read from. Wall time is M9's cost only; nothing scored reads it.

The clock is a parameter: ``call`` takes it, and tests pass a fake one. Only ``wall_clock``, the real clock the
runners hand in, reads time, and the determinism scan exempts that one function by name, not this module (unlike
stage 1b's ``serve.py``), so a clock read anywhere else here is still caught. The endpoint is held in memory only.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from collections.abc import Callable, Mapping
from typing import Any

from specgen1c.calls import Call, from_answer

Clock = Callable[[], float]
CHAT = "/v1/chat/completions"


class Connection:
    """A llama-server's OpenAI-compatible endpoint: its ``/props`` and one POST, answered as (status, bytes)."""

    def __init__(self, endpoint: str, timeout_s: float = 1800.0) -> None:
        self._base = endpoint.rstrip("/")
        self._timeout = timeout_s

    def props(self) -> dict[str, Any]:
        with urllib.request.urlopen(self._base + "/props", timeout=self._timeout) as r:
            props: dict[str, Any] = json.loads(r.read())
        return props

    def post(self, path: str, data: bytes) -> tuple[int, bytes]:
        req = urllib.request.Request(self._base + path, data=data, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=self._timeout) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as exc:
            with exc:  # the error's response holds the connection; close it on every path
                return exc.code, exc.read()


Post = Callable[[str, bytes], tuple[int, bytes]]


def call(post: Post, body: Mapping[str, Any], *, clock: Clock) -> Call:
    """One request, sent as stage 1's client sends it (``generate.Server.chat``: ``json.dumps`` of the body, UTF-8),
    and its answer as a ``Call``; the wall time is the clock's reading after it less the one before."""
    data = json.dumps(body).encode("utf-8")
    started = clock()
    status, raw = post(CHAT, data)
    wall_s = clock() - started
    return from_answer(status, raw, messages=body["messages"], wall_s=wall_s)


def wall_clock() -> float:
    """The real clock: monotonic seconds. The one function here the determinism scan exempts."""
    import time  # noqa: PLC0415 - held inside the one exempt function, so the scan sees every other line of the module

    return time.monotonic()
