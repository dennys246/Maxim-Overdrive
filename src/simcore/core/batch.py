"""A tick's batch (`sim_core.md` §4; `sem_stimuli.md` §4.1's step 1): the check `Simulation.step` holds it to before
anything applies, and its application, record by record in key order, with what the tick's lanes need of it
(`npc_lanes.md` §3): the bodies joined and left, and each joined actor's logged-intent receipts.

Split from `simulation` along that line (agent line part 4, S5 Architecture A-N3): the step orchestrates the tick, and
this module owns what a batch is and what applying it yields.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from simcore.core.applier import Applier, Outcome, Resolve
from simcore.core.body.world import BodyTick
from simcore.core.intents import LogRecord, Record
from simcore.core.lines import AgentFailed, AgentReady, Join, Leave
from simcore.core.stimuli.npc_lanes import Joined
from simcore.core.stimuli.receipts import logged_receipt
from simcore.core.stimuli.wire import Receipt
from simcore.core.world import HeatSource

__all__ = ["Applied", "apply_batch", "check_batch", "edits_cells", "lifecycle"]


def check_batch(tick: int, batch: tuple[object, ...], *, tick_us: int) -> None:
    """Raise ``ValueError`` unless ``batch`` is ``tick``'s: records and lines only, each for this tick and within it,
    one ``(actor_id, seq)`` per intent, in strictly increasing key order."""
    records: list[Record] = []
    for r in batch:
        if not isinstance(r, Record):
            raise ValueError(f"step takes records and lines, got {type(r).__name__}")
        if r.apply_tick != tick:
            raise ValueError(f"a record for tick {r.apply_tick} reached tick {tick}")
        if isinstance(r, LogRecord) and r.apply_us >= tick_us:
            raise ValueError(f"apply_us {r.apply_us} is not within a {tick_us} us tick")
        records.append(r)
    ids = [(r.actor_id, r.seq) for r in records if isinstance(r, LogRecord)]  # a line is no intent (DD-S1)
    if len(set(ids)) != len(ids):
        raise ValueError("a batch repeats an (actor_id, seq), the intent id receipts carry (boundaries.md §6.1)")
    keys = [r.key for r in records]
    if any(keys[i + 1] <= keys[i] for i in range(len(keys) - 1)):
        raise ValueError("records must be in strictly increasing key order (boundaries.md §6.2)")


def edits_cells(record: Record) -> bool:
    return isinstance(record, LogRecord) and record.params.edits_cells


def lifecycle(record: Record) -> tuple[int, int] | None:
    """A lifecycle line's ``actor_id`` and reason number, as digest member 5 carries them (O221 R3)."""
    return (record.actor_id, record.reason_number) if isinstance(record, AgentReady | AgentFailed) else None


@dataclass(frozen=True)
class Applied:
    """What step 1 did: each record's outcome in key order, the joined bodies as it left them, the actors whose
    ``leave`` applied, and each joined actor's receipts in ``seq`` order."""

    outcomes: tuple[Outcome, ...]
    joined: Mapping[int, Joined]
    left: frozenset[int]
    receipts: Mapping[int, tuple[Receipt, ...]]


def apply_batch(
    applier: Applier,
    batch: tuple[Record, ...],
    t: BodyTick,
    *,
    sources: dict[str, HeatSource],
    resolve: Resolve,
    joined: dict[int, Joined],
) -> Applied:
    """Step 1: each record's stage 2 in key order. A receipt is decided as its intent's stage 2 ends, when a refused
    intent has changed nothing, so its actor's hand is the hand that refused it (``no_igniter``'s kind)."""
    left, receipts, outcomes = set[int](), dict[int, list[Receipt]](), list[Outcome]()
    for record in batch:
        outcome = applier.apply_record(record, t, sources=sources, resolve=resolve)
        outcomes.append(outcome)
        if isinstance(record, Join) and outcome.success:
            joined[record.actor_id] = Joined(record.body_key, record.bindings)
        elif isinstance(record, Leave) and outcome.success:
            left.add(record.actor_id)
        elif isinstance(record, LogRecord) and record.actor_id in joined:
            empty = t.held(record.actor_id) is None
            receipt = logged_receipt(record.seq, record.invocation, outcome.code, hand_empty=empty)
            receipts.setdefault(record.actor_id, []).append(receipt)
    by_actor = {a: tuple(sorted(rs, key=lambda r: r.seq)) for a, rs in receipts.items()}
    return Applied(tuple(outcomes), joined, frozenset(left), by_actor)
