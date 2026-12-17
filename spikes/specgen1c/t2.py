"""T2 (brief §4; plan step 3): a sample is the list call, then, if a list passed, the geometry call on that list.

- **The geometry loop** is stage 1b's on ``parts.insert``'s text: each ``r1p`` reply gets the list as its plan and
  runs steps 1 to 5 unchanged (``check_attempt``), and the list check (``listcheck``) runs after step 5. An attempt
  passes on stage 1b's rule and no ``parts_count``; the loop ends as stage 1b's does (``loop.ends``'s causes, with
  that pass); the scored attempt is stage 1b's choice (``loop.scored``).
- **What is fed back:** stage 1b's faults in step order, in stage 1c's corrected sentences (``load_sentences_1b``,
  O165), then each ``parts_count`` (step 6) with the part's index and name, then the closing sentence: one turn.
- **A sample whose list never passed** makes no geometry call and names no scored object (``scored`` is None): it
  fails M1 (brief §4).
- **Under T3** (``Setting.rounds``), the rounds (``round.run_rounds``, brief §5) run on the scored attempt when it
  passed M1; a kept revision's round call becomes the scored object.

Seeds are the schedule's (``seeds.call_seed``). Both calls decode under their schema's grammar (brief §4: "under a
grammar from its schema"), so ``insert`` and step 1 read every reply as A3 and the record needs no flag for it. Only a
local r1 arm with corner-and-size boxes runs here (B3's form, the only one the examples and ``r1p``'s schema are
written in), judged by its flags: a hosted arm's schema would be held on this side (O110), and an arm without H3
would read T2's boxes as min/max corners.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import protocol  # stage 1's, read-only
from specgen1b import feedback as feedback_1b
from specgen1b import loop
from specgen1b.arms import Arm
from specgen1b.check import Checked
from specgen1b.faults import Fault
from specgen1b.instrument import Instrument
from specgen1b.pack import Pack

from specgen1c import host, listcall, listcheck, request
from specgen1c.engine import Engine
from specgen1c.feedback import count_sentence, load_sentences_1b
from specgen1c.listcheck import OnList, check_on_list
from specgen1c.parts import PartsList
from specgen1c.round import VERDICT_KEYS, Look, check_arm, current, run_rounds
from specgen1c.seeds import GEOMETRY, RETRIES, call_seed
from specgen1c.texts import Texts, geometry_messages, r1p_schema
from specgen1c.view import VERSIONS as VIEWS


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
    rounds: bool  # T3: the look-and-revise loop runs after the geometry call (brief §5)
    view: str  # the view T3's rounds show (view.VERSIONS); named by the pipeline only under T3 (O181)

    def __post_init__(self) -> None:
        """An unknown view is refused here, before any call spends a seed (rulings review T-SF, A-N2, E-N4)."""
        if self.view not in VIEWS:
            raise ValueError(f"no view {self.view!r}; T3 shows one of {list(VIEWS)}")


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
    """Stage 1b's causes with T2's pass; ``DECLINED`` is left out, since only a hosted schema declines (O110)."""
    return passed or c.klass == protocol.TRUNCATED or attempt == RETRIES


def run_geometry(
    t: Setting, *, prompt: str, listed: PartsList, seed: int
) -> tuple[tuple[dict[str, Any], ...], tuple[OnList, ...]]:
    """The geometry call on a list that passed, up to 1 + retries attempts in one conversation: each call's record,
    and each attempt as checked."""
    messages = geometry_messages(t.pack, t.texts, t.arm, prompt, listed)
    schema = r1p_schema(t.pack)
    records: list[dict[str, Any]] = []
    attempts: list[OnList] = []
    for attempt in range(RETRIES + 1):
        s = call_seed(seed, GEOMETRY, attempt=attempt)
        body = request.body(messages=messages, seed=s, engine=t.engine, decoding=t.decoding, schema=schema)
        call = host.call(t.post, body, clock=t.clock)
        finish = "length" if call.context_overflow else call.finish  # an overflow is a truncated reply
        on = check_on_list(call.content, finish, listed, arm=t.arm, inst=t.inst, arms_yaml=t.arms_yaml)
        c, counts = on.checked, on.counts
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
        attempts.append(on)
        if _ends(c, passed, attempt):
            return tuple(records), tuple(attempts)
        record["fed_back"] = fed_back(t.arm, c, counts, listed)
        messages = [
            *messages,
            {"role": "assistant", "content": call.content},
            {"role": "user", "content": record["fed_back"]},
        ]
    raise AssertionError("the last attempt always ends the loop")  # pragma: no cover - _ends holds at RETRIES


def look(t: Setting) -> Look:
    """The rounds' setting from the sample's."""
    return Look(
        post=t.post, clock=t.clock, engine=t.engine, decoding=t.decoding, pack=t.pack, texts=t.texts, arm=t.arm,
        inst=t.inst, arms_yaml=t.arms_yaml, view=t.view,
    )  # fmt: skip


def mechanisms(t: Setting) -> dict[str, Any]:
    """The pipeline's ``mechanisms`` for samples this setting makes (O181; ``records.pipeline``): T2 always (its list
    call runs first), T3 as ``rounds`` says, and the view only under T3, the one setting that shows it. Derived here
    from the setting the calls run with, so a runner never writes them by hand; the reader can still check only T2
    exactly and T3 one way (``records.check_mechanisms_ran``), and the rest is the scorer's (rulings review A-S1)."""
    return {"t2": True, "t3": t.rounds, "view": t.view if t.rounds else None}


def run_sample(t: Setting, *, row: Mapping[str, Any], seed: int) -> Sample:
    """One T2 sample: the list call, then the geometry call if a list passed, then (T3) the rounds on the scored
    attempt if it passed M1. ``row`` is the prompt's stage 1 row: its ``text`` is the prompt, and the whole row is
    the meta M2's flags read (``single_ok``, ``expect``), as stage 1b's scorer reads it."""
    check_arm(t.arm)
    prompt, meta = row["text"], row
    got = listcall.run_list(
        t.post, clock=t.clock, engine=t.engine, decoding=t.decoding, texts=t.texts, prompt=prompt, seed=seed
    )
    if got.listed is None:
        return Sample(got.calls, None)
    geometry, attempts = run_geometry(t, prompt=prompt, listed=got.listed, seed=seed)
    calls = (*got.calls, *geometry)
    i = loop.scored(geometry)
    best = attempts[i]
    if not (t.rounds and best.checked.m1_pass):
        return Sample(calls, len(got.calls) + i)
    start = current(best.text, best.checked, got.listed, best.counts, meta)
    looked = run_rounds(look(t), prompt=prompt, seed=seed, start=start, meta=meta)
    scored = len(got.calls) + i if looked.scored_round == 0 else len(calls) + looked.scored_round - 1
    return Sample((*calls, *looked.calls), scored)
