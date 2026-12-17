"""Stage 1b's loop alone, as stage 1c runs it (brief §2, §3; plan step 5): one geometry call per sample, no list and
no rounds. Step P (B3 on pack 5 against B3 on pack 4, O165) and T1 (thinking on against off) run it, until a step
keeps T2 or T3.

It is stage 1b's ``loop.run_sample`` with two things changed, both the brief's: the request is stage 1c's
(``request.body``: the engine's cap, thinking on or off), and the faults are fed back in stage 1c's corrected copy of
stage 1b's sentences (``sentences_1b.yaml``, O165), which ``loop.run_sample`` can't take because stage 1b is frozen.
Everything else is stage 1b's own: its pack's messages, its checks (``check_attempt``), its pass, end and fed rules
(``loop.passes``, ``loop.ends``, ``loop.fed``) and its scored attempt (``loop.scored``). Only a local arm runs here,
decoding under its schema; a hosted arm's path is the final test's (O110).

Seeds are the schedule's geometry seeds (``seeds.call_seed``), which are stage 1's ``protocol.retry_seed``.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from specgen1b import feedback as feedback_1b
from specgen1b import loop
from specgen1b.arms import Arm
from specgen1b.check import check_attempt
from specgen1b.instrument import Instrument
from specgen1b.pack import Pack

from specgen1c import host, request
from specgen1c.engine import Engine
from specgen1c.feedback import load_sentences_1b
from specgen1c.round import VERDICT_KEYS
from specgen1c.seeds import GEOMETRY, RETRIES, call_seed

MECHANISMS = {"t2": False, "t3": False, "view": None}  # O181: this loop makes no list call and no round


@dataclass(frozen=True)
class Setting:
    """What every call of a sample of stage 1b's loop alone is made with."""

    post: host.Post
    clock: host.Clock
    engine: Engine
    decoding: Mapping[str, Any]
    pack: Pack
    arm: Arm
    inst: Instrument
    arms_yaml: Mapping[str, Any]

    def __post_init__(self) -> None:
        """A hosted arm is refused before any call spends a seed: its schema is held on this side (O110)."""
        if self.arm.hosted:
            raise ValueError(f"stage 1b's loop alone runs a local arm here, not {self.arm.name}")
        if self.inst.retries != RETRIES:  # the seed schedule's retries are stage 1b's loop's (round 1 AW-7)
            raise ValueError(f"the instrument retries {self.inst.retries} times; the seed schedule allows {RETRIES}")


@dataclass(frozen=True)
class Sample:
    calls: tuple[dict[str, Any], ...]
    scored: int  # an index into ``calls``: this loop always makes a geometry call


def mechanisms() -> dict[str, Any]:
    """The pipeline's ``mechanisms`` for samples this loop makes (O181; ``records.pipeline``): a fresh copy."""
    return dict(MECHANISMS)


def run_sample(t: Setting, *, row: Mapping[str, Any], seed: int) -> Sample:
    """One sample: up to 1 + retries geometry attempts in one conversation, each retry appending the reply and its
    feedback, as ``loop.run_sample`` makes them. ``row`` is the prompt's stage 1 row; its ``text`` is the prompt."""
    messages = t.pack.messages(t.arm, row["text"])
    schema = t.pack.schema(t.arm)
    sentences = load_sentences_1b()
    records: list[dict[str, Any]] = []
    for attempt in range(RETRIES + 1):
        s = call_seed(seed, GEOMETRY, attempt=attempt)
        body = request.body(messages=messages, seed=s, engine=t.engine, decoding=t.decoding, schema=schema)
        call = host.call(t.post, body, clock=t.clock)
        finish = "length" if call.context_overflow else call.finish  # an overflow is a truncated reply
        c = check_attempt(call.content, finish, arm=t.arm, grammar=True, inst=t.inst, arms_yaml=t.arms_yaml)
        stage1b = loop.attempt_record(attempt=attempt, seed=s, reply=call.reply(), wall_s=call.wall_s, c=c, arm=t.arm)
        record = {
            **call.record(role=GEOMETRY, round_=None, attempt=attempt),
            **{k: stage1b[k] for k in VERDICT_KEYS},
            "passes": stage1b["passes"],
            "faults": stage1b["faults"],
            "fed_back": None,
        }
        records.append(record)
        if loop.ends(t.arm, c, attempt, RETRIES):
            return Sample(tuple(records), loop.scored(records))
        record["fed_back"] = feedback_1b.message(loop.fed(t.arm, c), sentences)
        messages = [
            *messages,
            {"role": "assistant", "content": call.content},
            {"role": "user", "content": record["fed_back"]},
        ]
    raise AssertionError("the last attempt always ends the loop")  # pragma: no cover - loop.ends holds at RETRIES
