"""The look-and-revise loop's two rules (brief §5, T3), as pure functions of checked objects; no model call.

- **Replacement:** a revision replaces the current object only if it passes M1 and, each counted separately, has no
  M2 flag the current object lacks, no more step 5 faults and no more list faults. The counts are never summed (a
  revision that trades a step 5 fault for a list fault is not kept), and flags are compared as sets (a revision that
  trades one M2 flag for another is not kept).
- **The scored object** is the current one when the loop ends: at ``done``, at a reply that fails to read, or after 3
  rounds. The loop runs only on an object that passed M1. So the loop never lowers M1 or C1 candidates (C1's
  automatic part is stage 1b's ``outcomes.Outcome.c1_candidate``; the test holds the loop to it, never a copy).

A round's outcome is ``kept``, ``failed_m1`` or ``not_kept`` for a revision, ``list_refused`` for a T2 revision
whose revised list fails the list call's refusals (O165: it is never checked further, and the loop goes on), or
``done`` or ``unread`` for a reply that ends the loop; the first four become the next rounds' history lines
(``feedback.history_line``).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

ROUNDS = 3  # brief §5: the loop ends after 3 rounds (the seed schedule reads it here)
KEPT, FAILED_M1, NOT_KEPT, DONE, UNREAD = "kept", "failed_m1", "not_kept", "done", "unread"
LIST_REFUSED = "list_refused"
ENDS = (DONE, UNREAD)


@dataclass(frozen=True)
class Standing:
    """What the rules read of one checked object: M1, its M2 flags by name, and its two fault counts."""

    m1_pass: bool
    m2_flags: frozenset[str]
    step5_faults: int
    list_faults: int  # 0 when there is no list (T3 without T2)


@dataclass(frozen=True)
class RoundReply:
    """One round's reply as read: ``done``, ``unread`` (it failed to read), ``list_refused`` (a T2 revision whose
    list was refused), or a revision with its standing."""

    kind: str  # "done", "unread", "list_refused" or "revision"
    standing: Standing | None = None

    def __post_init__(self) -> None:
        if (self.kind == "revision") != (self.standing is not None) or self.kind not in (
            *ENDS,
            LIST_REFUSED,
            "revision",
        ):
            raise ValueError(f"a round reply is done, unread, list_refused, or a revision with its standing: {self!r}")


def replaces(current: Standing, revision: Standing) -> bool:
    return (
        revision.m1_pass
        and revision.m2_flags <= current.m2_flags
        and revision.step5_faults <= current.step5_faults
        and revision.list_faults <= current.list_faults
    )


def outcome(current: Standing, reply: RoundReply) -> str:
    if reply.kind != "revision":
        return reply.kind
    assert reply.standing is not None
    if not reply.standing.m1_pass:
        return FAILED_M1
    return KEPT if replaces(current, reply.standing) else NOT_KEPT


@dataclass(frozen=True)
class Loop:
    """A finished loop: each round's outcome, and the scored object (0: the attempt's object; k: round k's revision)."""

    outcomes: tuple[str, ...]
    scored: int
    standing: Standing


def run_rounds(start: Standing, replies: Sequence[RoundReply]) -> Loop:
    """The loop over the rounds' replies in order. Replies past the loop's end are a caller's bug and refused."""
    if not start.m1_pass:
        raise ValueError("the loop runs only on a sample whose scored attempt passed M1 (brief §5)")
    outcomes: list[str] = []
    current, scored = start, 0
    for k, reply in enumerate(replies, start=1):
        if k > ROUNDS or (outcomes and outcomes[-1] in ENDS):
            raise ValueError(f"reply {k} comes after the loop ended ({outcomes})")
        found = outcome(current, reply)
        outcomes.append(found)
        if found == KEPT:
            assert reply.standing is not None
            current, scored = reply.standing, k
    return Loop(tuple(outcomes), scored, current)


def ended(outcomes: Sequence[str]) -> bool:
    """Whether the loop is over after these rounds: a ``done``, an unread reply, or the third round."""
    return len(outcomes) >= ROUNDS or bool(outcomes and outcomes[-1] in ENDS)
