"""The chat stage 1b's loop calls, as stage 1c makes it (plan step 2; review A-1): the loop keeps building the
conversation, checking each reply and feeding faults back, while the request is stage 1c's (``request.body``: the
engine's cap, the decoding with thinking on or off) and each call is kept whole (``calls.Call``: the thinking text,
the messages' digest) in ``kept``, in the order made, for the runner to record with its role and round.

Whether the server decodes under a schema is the loop's (its ``constrained``, which also sets how it judges a reply):
a chat given a schema the loop's body lacks, or none where it has one, is refused in every mode (delta W-3).
``same_as_loop`` is the replay check's: the request must be, byte for byte, the body the loop built, or the call is
refused before it is sent. Every other caller leaves it off, since its engine or decoding differs from stage 1b's.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any

import generate  # stage 1's, read-only
from specgen1b.loop import Chat

from specgen1c import host, request
from specgen1c.calls import Call
from specgen1c.engine import Engine


class NotTheLoopsRequest(RuntimeError):
    """``request.body`` built another request than the one stage 1b's loop built, under ``same_as_loop``."""


def loop_chat(
    post: host.Post,
    *,
    clock: host.Clock,
    engine: Engine,
    decoding: Mapping[str, Any],
    schema: Mapping[str, Any] | None,
    kept: list[Call],
    same_as_loop: bool = False,
) -> Chat:
    """``schema`` is the arm's, given here rather than read back from the loop's body, so
    the replay's byte check compares it too (review N4)."""

    def chat(built: dict[str, Any]) -> tuple[generate.Reply, float | None]:
        ours = request.body(
            messages=built["messages"], seed=built["seed"], engine=engine, decoding=decoding, schema=schema
        )
        if ("response_format" in built) != (schema is not None):  # delta W-3: the loop judges as the server decodes
            raise NotTheLoopsRequest("the loop and this chat disagree on whether the server decodes under a schema")
        if same_as_loop and json.dumps(ours) != json.dumps(built):
            raise NotTheLoopsRequest("request.body builds another request than stage 1b's loop")
        c = host.call(post, ours, clock=clock)
        kept.append(c)
        return c.reply(), c.wall_s

    return chat
