"""One model call as stage 1c records it (brief §6, §9; plan step 2): the reply and the thinking text kept apart,
tokens in and out, the finish, any context overflow, the wall time and the digest of the messages sent.

This module reads a server's answer and makes the record; it opens no connection and reads no clock (``host.py``
does both). The thinking text is kept whole and never parsed: nothing here or downstream reads it but the record.
"""

from __future__ import annotations

import json
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import generate  # stage 1's, read-only

from simcore.core.digest import digest

OVERFLOW_TYPE = generate.OVERFLOW_TYPE  # arms.yaml::protocol.context_overflow: llama-server's error.type for it
SHOWN = 300  # how much of a refused answer a CallFailed quotes


class CallFailed(RuntimeError):
    """The server answered with something other than a reply or the context-overflow refusal."""


@dataclass(frozen=True)
class Call:
    content: str
    reasoning: str | None
    finish: str | None
    context_overflow: bool
    prompt_tokens: int | None
    completion_tokens: int | None
    wall_s: float | None
    messages_digest: str

    @property
    def reasoning_chars(self) -> int:
        return len(self.reasoning or "")

    def reply(self) -> generate.Reply:
        """The call as stage 1's ``Reply``, which stage 1b's loop reads (its thinking only as a length)."""
        return generate.Reply(
            self.content, self.finish, self.reasoning_chars, self.prompt_tokens, self.completion_tokens,
            context_overflow=self.context_overflow,
        )  # fmt: skip

    def record(self, *, role: str, round_: int | None, attempt: int, seed: int) -> dict[str, Any]:
        """The call's line in a run record (``records.CALL_KEYS``)."""
        return {
            "role": role,
            "round": round_,
            "attempt": attempt,
            "seed": seed,
            "messages_digest": self.messages_digest,
            "raw": self.content,
            "reasoning": self.reasoning,
            "finish": self.finish,
            "context_overflow": self.context_overflow,
            "reasoning_chars": self.reasoning_chars,
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "wall_s": None if self.wall_s is None else round(self.wall_s, 3),
        }


def messages_digest(messages: Sequence[Mapping[str, str]]) -> str:
    return digest([dict(m) for m in messages])


def from_answer(status: int, raw: bytes, *, messages: Sequence[Mapping[str, str]], wall_s: float | None) -> Call:
    """The call a server's HTTP answer makes: a 200's reply, a 400 overflow's empty one, or ``CallFailed``."""
    if wall_s is not None and not (math.isfinite(wall_s) and wall_s >= 0):
        raise ValueError(f"wall_s is a finite time of at least 0, not {wall_s!r}")
    md = messages_digest(messages)
    if status == 400 and _error_type(raw) == OVERFLOW_TYPE:
        return Call("", None, None, True, None, None, wall_s, md)
    if status != 200:
        raise CallFailed(f"the server answered {status}: {_shown(raw)}")
    choice, usage = _reply_parts(raw)
    message = choice.get("message")
    message = message if isinstance(message, Mapping) else {}
    return Call(
        _text(message.get("content")) or "",
        _text(message.get("reasoning_content")),
        _text(choice.get("finish_reason")),
        False,
        _count(usage.get("prompt_tokens")),
        _count(usage.get("completion_tokens")),
        wall_s,
        md,
    )


def _reply_parts(raw: bytes) -> tuple[Mapping[str, Any], Mapping[str, Any]]:
    try:
        payload = json.loads(raw)
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise CallFailed(f"the server's reply isn't JSON: {_shown(raw)}") from exc
    choices = payload.get("choices") if isinstance(payload, dict) else None
    if not (isinstance(choices, list) and choices and isinstance(choices[0], Mapping)):
        raise CallFailed(f"the server's reply has no choice: {_shown(raw)}")
    usage = payload.get("usage")
    return choices[0], usage if isinstance(usage, Mapping) else {}


def _text(value: object) -> str | None:
    if value is None or isinstance(value, str):
        return value
    raise CallFailed(f"a reply field is {type(value).__name__}, not text")


def _count(value: object) -> int | None:
    if value is None or (isinstance(value, int) and not isinstance(value, bool) and value >= 0):
        return value
    raise CallFailed(f"a token count is {value!r}, not a whole number")


def _error_type(raw: bytes) -> str | None:
    """llama-server's ``error.type``, or None when the answer isn't its error shape."""
    try:
        payload = json.loads(raw)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None  # not its error shape: the caller refuses the answer as a failure, quoting it
    err = payload.get("error") if isinstance(payload, dict) else None
    kind = err.get("type") if isinstance(err, dict) else None
    return kind if isinstance(kind, str) else None


def _shown(raw: bytes) -> str:
    text = raw.decode("utf-8", "replace")
    return text if len(text) <= SHOWN else text[:SHOWN] + "…"
