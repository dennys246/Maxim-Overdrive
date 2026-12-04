"""The host side of a stage 1b run: the model behind a ``loop.Chat``, and the wall time of each call for M9's cost
(nothing scored reads it). This is the only stage 1b module that reads a clock or opens a connection, as
``simcore/host`` is in the engine (the determinism scan exempts it by name).

- **Local models** are stage 1's frozen llama-server (``generate.Server``), checked as stage 1 checks it (its build,
  model file, context and slots; ``generate.check_server``) and its weights against stage 1's ``freeze.sha256``.
- **C2** (brief §6; O109, O110) is Anthropic's Messages API through its SDK, with the key in ``ANTHROPIC_API_KEY``,
  never in the tree (plan §7). What it is asked, how its reply is read and its spend ledger are ``hosted.py``'s,
  frozen; this module only makes the client, times the call, and hands the ledger each call's usage and retries.
"""

from __future__ import annotations

import datetime
import os
import time
from collections.abc import Mapping
from typing import Any

import anthropic
import generate  # stage 1's, read-only

from specgen1b import hosted as h
from specgen1b.loop import Chat


def timed(server: generate.Server) -> Chat:
    def chat(body: dict[str, Any]) -> tuple[generate.Reply, float | None]:
        started = time.monotonic()
        reply = server.chat(body)
        return reply, time.monotonic() - started

    return chat


def local(endpoint: str, arms_yaml: Mapping[str, Any], model: str) -> tuple[Chat, str]:
    """A checked local server's chat and its build_info, or ``generate.RunRefused``."""
    server = generate.Server(endpoint)
    runtime = generate.check_server(server.props(), arms_yaml, model)
    return timed(server), runtime


def today() -> str:
    """The UTC date a C2 run starts, for its header (brief §6)."""
    return datetime.datetime.now(datetime.UTC).date().isoformat()


def client(provider: str) -> Any:
    """C2's API client, or ``hosted.HostedNotBuilt`` when the provider isn't one the spike has or its key is unset."""
    if provider not in h.PROVIDERS:
        raise h.HostedNotBuilt(f"C2 has a client for {list(h.PROVIDERS)}, not {provider!r} (O109)")
    key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not key:  # the SDK would only fail at the first request, after the test prompts are read (delta 1, SF-1)
        raise h.HostedNotBuilt("C2's key isn't in ANTHROPIC_API_KEY (plan §7): set it before the run")
    return anthropic.Anthropic(api_key=key, max_retries=h.MAX_RETRIES, timeout=900.0)


def hosted(api: Any, model: str, spend: h.Spend) -> tuple[Chat, str]:
    """C2's chat and the SDK it runs on. Each call is reserved before it is made and settled before its reply is
    read, so a reply that is then refused still counts against the cap."""

    def chat(body: dict[str, Any]) -> tuple[generate.Reply, float | None]:
        req = h.request(body, model=model)
        call = spend.reserve(req)
        started = time.monotonic()
        raw = api.messages.with_raw_response.create(**req)
        wall_s = time.monotonic() - started
        message = raw.parse()
        spend.settle(call, req, message.usage, raw.retries_taken)
        return h.reply(message, model=model), wall_s

    return chat, f"anthropic-python {anthropic.__version__}"
