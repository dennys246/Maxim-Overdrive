"""The host side of a stage 1b run: the model behind a ``loop.Chat``, and the wall time of each call for M9's cost
(nothing scored reads it). This is the only stage 1b module that reads a clock or opens a connection, as
``simcore/host`` is in the engine (the determinism scan exempts it by name).

- **Local models** are stage 1's frozen llama-server (``generate.Server``), checked as stage 1 checks it (its build,
  model file, context and slots; ``generate.check_server``) and its weights against stage 1's ``freeze.sha256``.
- **C2,** the hosted ceiling diagnostic (brief §6), isn't built: its provider, model and spend cap are the owner's
  to set (plan §9). ``hosted`` refuses unless all three are given, and refuses even then, naming what remains.
"""

from __future__ import annotations

import time
from collections.abc import Mapping
from typing import Any

import generate  # stage 1's, read-only

from specgen1b.loop import Chat


class HostedNotBuilt(RuntimeError):
    """C2's hosted call waits on the owner's choice of provider, model and spend cap (plan §9)."""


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


def hosted(provider: str | None, model: str | None, spend_cap_usd: float | None) -> Chat:
    missing = [n for n, v in (("provider", provider), ("model", model), ("spend cap", spend_cap_usd)) if v is None]
    if missing:
        raise HostedNotBuilt(f"C2 needs the owner's {', '.join(missing)} before it can run (plan §9)")
    raise HostedNotBuilt(
        f"C2's hosted client for {provider} isn't built: it is written, with its spend cap enforced and its header's"
        " provider, model and date, once the owner names them (plan §9; brief §6)"
    )
