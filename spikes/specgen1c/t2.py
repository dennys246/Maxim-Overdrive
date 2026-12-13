"""T2 (brief §4; plan step 3): a sample is the list call, then, if a list passed, the geometry call on that list.

- **The geometry loop** is stage 1b's on ``parts.insert``'s text: each ``r1p`` reply gets the list as its plan and
  runs steps 1 to 5 unchanged (``check_attempt``), and the list check (``listcheck``) runs after step 5. An attempt
  passes on stage 1b's rule and no ``parts_count``; the loop ends as stage 1b's does (``loop.ends``'s causes, with
  that pass); the scored attempt is stage 1b's choice (``loop.scored``).
- **What is fed back:** stage 1b's faults in step order, in stage 1c's corrected sentences (``load_sentences_1b``,
  O165), then each ``parts_count`` (step 6) with the part's index and name, then the closing sentence: one turn.
- **A sample whose list never passed** makes no geometry call and names no scored object (``scored`` is None): it
  fails M1 (brief §4).

Seeds are the schedule's (``seeds.call_seed``). ``constrained`` is the call's one value for whether the server decodes
under a schema, the one ``insert`` and step 1 are given. Only local arms run here: a hosted arm's schema is held on
this side (O110), which this loop doesn't do, so one is refused.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import protocol  # stage 1's, read-only
from specgen1b import feedback as feedback_1b
from specgen1b import loop
from specgen1b.arms import Arm
from specgen1b.check import Checked, check_attempt
from specgen1b.faults import Fault
from specgen1b.instrument import Instrument
from specgen1b.pack import Pack
from specgen1b.reply import DECLINED

from specgen1c import host, listcall, listcheck, request
from specgen1c.engine import Engine
from specgen1c.feedback import count_sentence, load_sentences_1b
from specgen1c.parts import PartsList, insert
from specgen1c.seeds import GEOMETRY, RETRIES, call_seed
from specgen1c.texts import Texts, geometry_messages, r1p_schema

# What stage 1b's attempt record says of the check, kept on a geometry call beside stage 1c's own call record
VERDICT_KEYS = ("klass", "verdict", "m1_pass", "step5_ran", "diagnostics")


@dataclass(frozen=True)
class Setting:
    """What every call of a T2 sample is made with."""

    post: host.Post
    clock: host.Clock
    engine: Engine
    decoding: Mapping[str, Any]
    pack: Pack
    texts: Texts
    arm: Arm
    inst: Instrument
    arms_yaml: Mapping[str, Any]
    constrained: bool


@dataclass(frozen=True)
class Sample:
    calls: tuple[dict[str, Any], ...]
    scored: int | None  # an index into ``calls``; None when no list passed


def fed_back(arm: Arm, c: Checked, counts: Sequence[Fault], listed: PartsList) -> str:
    """One user turn: stage 1b's faults (when stage 1b's pass failed), then the ``parts_count`` faults, then closing."""
    s = load_sentences_1b()
    ours = [] if loop.passes(arm, c) else sorted(loop.fed(arm, c), key=lambda f: f.step)
    words = [feedback_1b.sentence(f, s) for f in ours] + [count_sentence(f, listed) for f in counts]
    return " ".join([*words, s.closing])


def _ends(c: Checked, passed: bool, attempt: int) -> bool:
    return passed or c.klass in (protocol.TRUNCATED, DECLINED) or attempt == RETRIES


def run_geometry(t: Setting, *, prompt: str, listed: PartsList, seed: int) -> tuple[dict[str, Any], ...]:
    """The geometry call on a list that passed, up to 1 + retries attempts in one conversation."""
    messages = geometry_messages(t.pack, t.texts, t.arm, prompt, listed)
    schema = r1p_schema(t.pack) if t.constrained else None
    records: list[dict[str, Any]] = []
    for attempt in range(RETRIES + 1):
        s = call_seed(seed, GEOMETRY, attempt=attempt)
        body = request.body(messages=messages, seed=s, engine=t.engine, decoding=t.decoding, schema=schema)
        call = host.call(t.post, body, clock=t.clock)
        finish = "length" if call.context_overflow else call.finish  # an overflow is a truncated reply
        text = insert(call.content, listed, grammar=t.constrained)
        c = check_attempt(text, finish, arm=t.arm, grammar=t.constrained, inst=t.inst, arms_yaml=t.arms_yaml)
        counts = listcheck.list_faults(listed, c)
        passed = listcheck.passes(t.arm, c, counts)
        stage1b = loop.attempt_record(attempt=attempt, seed=s, reply=call.reply(), wall_s=call.wall_s, c=c, arm=t.arm)
        record = {
            **call.record(role=GEOMETRY, round_=None, attempt=attempt),
            **{k: stage1b[k] for k in VERDICT_KEYS},
            "passes": passed,
            "faults": [*stage1b["faults"], *feedback_1b.as_records(counts)],
            "fed_back": None,
        }
        records.append(record)
        if _ends(c, passed, attempt):
            return tuple(records)
        record["fed_back"] = fed_back(t.arm, c, counts, listed)
        messages = [
            *messages,
            {"role": "assistant", "content": call.content},
            {"role": "user", "content": record["fed_back"]},
        ]
    raise AssertionError("the last attempt always ends the loop")  # pragma: no cover - _ends holds at RETRIES


def run_sample(t: Setting, *, prompt: str, seed: int) -> Sample:
    """One T2 sample: the list call, then the geometry call if a list passed."""
    if t.arm.hosted:
        raise ValueError(f"T2 runs local arms; {t.arm.name} is hosted, and its schema is held on this side (O110)")
    got = listcall.run_list(
        t.post, clock=t.clock, engine=t.engine, decoding=t.decoding, texts=t.texts, prompt=prompt, seed=seed,
        constrained=t.constrained,
    )  # fmt: skip
    if got.listed is None:
        return Sample(got.calls, None)
    geometry = run_geometry(t, prompt=prompt, listed=got.listed, seed=seed)
    return Sample((*got.calls, *geometry), len(got.calls) + loop.scored(geometry))
