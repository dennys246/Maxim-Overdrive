"""The client's intents, parsed: every key checked, every number finite and in range, or a coded refusal.

The client is untrusted input (CLAUDE.md, Game engineering). A refusal is an ``error`` reply and changes nothing;
it never crashes the server or half-applies an intent. The slice knows ``move``, ``kindle``, ``strike`` and ``say``;
the plan's ``look`` never earned its place (the client turns the camera itself) and is ``unknown_type``. ``ask`` is
the server's, never the client's: the player's words near the AI's camera, mapped to a request from its closed set
(``ai.request_from``) and logged as data beside them, so a log whose words are redacted replays the same. A client's
intents go through ``parse_client``, which refuses an ``ask``; the log reader's go through ``parse``, which takes one.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from simcore.core.checks import shown
from slice2_server.ai import REQUESTS
from slice2_server.body import Command
from slice2_server.wire import WireRefused


@dataclass(frozen=True)
class Move:
    command: Command


@dataclass(frozen=True)
class Kindle:
    """Light whatever named solid is in front of the body, within reach. The server picks the target."""


@dataclass(frozen=True)
class Strike:
    """Hit whatever named solid is in front, within reach: harder, hotter and with recoil when in Overdrive."""


@dataclass(frozen=True)
class Say:
    """Words to one listener the player chose, ``to`` (O199): the vendor, or the AI through its camera's microphone.
    They reach that listener's voice as words and never its behaviour; the simulation ignores them. ``heard`` is
    whether they reached it, decided by the server (``hearing.hear``) and logged beside them: None in a client's
    intent, which may not claim it, and a bool in the log's."""

    text: str
    to: str
    heard: bool | None = None


@dataclass(frozen=True)
class Ask:
    """What the player's words near the AI's camera asked for, from its closed set, or None: words it heard that ask
    for nothing it can do. ``answered`` is whether the AI spoke a reply, which only an answered ask is charged for
    (``DataCenter.hear``); the server decides both (``hearing.hear``) and logs them, so replay never decides them."""

    act: str | None
    answered: bool


MAX_SAY = 200  # characters
LISTENERS = ("vendor", "ai")  # who a say can be to
Intent = Move | Kindle | Strike | Say | Ask


def _keys(raw: Mapping[str, object], allowed: set[str]) -> None:
    if set(raw) != allowed:
        raise WireRefused(
            "bad_intent", f"{shown(raw.get('type'))} takes keys {sorted(allowed)}, got {shown(sorted(raw))}"
        )


def _number(value: object, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise WireRefused("bad_intent", f"{name} must be a finite number")
    try:
        number = float(value)
    except OverflowError:  # an integer past a float's range (slice 2's build review, delta 2 trust SF2)
        raise WireRefused("bad_intent", f"{name} must be a finite number") from None
    if not math.isfinite(number):
        raise WireRefused("bad_intent", f"{name} must be a finite number")
    return number


def _move(raw: Mapping[str, object]) -> Move:
    _keys(raw, {"type", "dir", "effort", "overdrive"})
    direction, overdrive = raw["dir"], raw["overdrive"]
    if not isinstance(direction, list) or len(direction) != 2:
        raise WireRefused("bad_intent", "dir must be two numbers")
    x, y = _number(direction[0], "dir[0]"), _number(direction[1], "dir[1]")
    effort = _number(raw["effort"], "effort")
    if not 0.0 <= effort <= 1.0:
        raise WireRefused("bad_intent", "effort must be in [0, 1]")
    if not isinstance(overdrive, bool):
        raise WireRefused("bad_intent", "overdrive must be true or false")
    length = math.hypot(x, y)
    if length < 1e-9:  # standing still: no direction to normalise
        return Move(Command(0.0, 0.0, 0.0, overdrive))
    return Move(Command(x / length, y / length, effort, overdrive))


def _say(raw: Mapping[str, object], *, logged: bool) -> Say:
    """A say: a client's names its listener, and the log's adds whether it heard (only the server decides that)."""
    _keys(raw, {"type", "text", "to", "heard"} if logged else {"type", "text", "to"})
    text, to = raw["text"], raw["to"]
    if not isinstance(text, str) or not text.strip() or len(text) > MAX_SAY:
        raise WireRefused("bad_intent", f"text must be 1 to {MAX_SAY} characters")
    if to not in LISTENERS:
        raise WireRefused("bad_intent", f"to must be one of {list(LISTENERS)}, got {shown(to)}")
    heard = raw.get("heard")
    if logged and not isinstance(heard, bool):
        raise WireRefused("bad_intent", "heard must be true or false")
    return Say(text.strip(), str(to), heard if isinstance(heard, bool) else None)


def parse_client(raw: Mapping[str, object]) -> Intent:
    """A client's intent: any the log holds but ``ask``, which only the server makes (``hearing.hear``), and a say
    without ``heard``, which only the server decides."""
    if raw.get("type") == "ask":
        raise WireRefused("bad_intent", "ask is the server's, never a client's")
    if raw.get("type") == "say":
        return _say(raw, logged=False)
    return parse(raw)


def parse(raw: Mapping[str, object]) -> Intent:
    """An intent as the session log holds it: a client's, or the server's ``ask``."""
    kind = raw.get("type")
    if kind == "move":
        return _move(raw)
    if kind == "kindle":
        _keys(raw, {"type"})
        return Kindle()
    if kind == "strike":
        _keys(raw, {"type"})
        return Strike()
    if kind == "say":
        return _say(raw, logged=True)
    if kind == "ask":
        _keys(raw, {"type", "act", "answered"})
        act, answered = raw["act"], raw["answered"]
        if act is not None and act not in REQUESTS:
            raise WireRefused("bad_intent", f"act must be one of {list(REQUESTS)} or null, got {shown(act)}")
        if not isinstance(answered, bool):
            raise WireRefused("bad_intent", "answered must be true or false")
        return Ask(act, answered)  # type: ignore[arg-type]  # checked just above: None or one of REQUESTS
    raise WireRefused("unknown_type", f"no intent called {str(kind)[:40]!r}")


def check_order(parsed: Sequence[Intent]) -> None:
    """One tick's logged intents in the order the server writes them: an ask right after the say it answers, a heard
    one to the AI, and every such say followed by its ask (``hearing.record``). Nothing replays ``heard`` and the end
    digest doesn't hold it, so a log saying the AI didn't hear what it acted on would replay to a match and count
    wrong (fix pass review, TB1). The ask's act isn't checked against the words: a redacted log blanks them."""
    for before, after in zip([None, *parsed], [*parsed, None], strict=True):
        heard_by_ai = isinstance(before, Say) and before.to == "ai" and bool(before.heard)
        if heard_by_ai != isinstance(after, Ask):
            raise WireRefused("bad_intent", "a say and an ask that don't pair")
