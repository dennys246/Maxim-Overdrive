"""T3's round (brief §5; plan step 4): the look-and-revise loop's calls, on the rules ``rounds`` states.

- **A round** is a fresh conversation built from state: the geometry call's rules in pack 5's words with the round's
  slots and goal (``texts.round_instructions``); then one user turn: the prompt, the list (under T2, open to change),
  the current object re-serialized from its parsed form without ``intent`` or ``name``, one primitive per line
  (N-4), its view (``Look.view``, which the pipeline names, O181), and one line per earlier round
  (``feedback.history_line``).
- **Its grammar** is the arm's reply form (``round-1`` under T2) or ``done-1``, one call at the round's seed with no
  retry.
- **A reply** is ``done`` (``{"format": "done-1"}``), ``unread`` (it fails step 1: truncated, an overflow, or not
  parsed), or a revision. Under T2 a revision is split: its list is held to the list call's refusals
  (``parts.judge_list``, whose reader holds every name to the pattern; N-d, N2-a), and a refused list is
  ``list_refused``, checked no further (O165). A ``parts_budget`` refusal warns as the list call's does (O164; N6).
  The passing list goes with the ``r1p`` object to ``insert``, steps 1 to 5 and the list check, as T2's geometry
  call does; without T2 the revision is stage 1b's attempt.
- **The outcome** is ``rounds.outcome`` on the revision's standing: M1 and step 5's faults from stage 1b's check, M2's
  flags from stage 1's ``score.Sample`` as stage 1b's ``outcomes._degenerate`` reads them, and the list faults.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import generate  # stage 1's, read-only
import protocol  # stage 1's, read-only
import score  # stage 1's, read-only
from specgen1b import feedback as feedback_1b
from specgen1b import loop
from specgen1b.arms import Arm
from specgen1b.check import Checked, check_attempt
from specgen1b.faults import Fault
from specgen1b.instrument import Instrument
from specgen1b.pack import R1_KEY_ORDER, Pack
from specgen1b.reply import R1, read

from specgen1c import feedback, host, listcall, listcheck, request, rounds
from specgen1c.calls import Call
from specgen1c.engine import Engine
from specgen1c.parts import PartsList, judge_list
from specgen1c.rounds import DONE, LIST_REFUSED, UNREAD, RoundReply, Standing
from specgen1c.seeds import ROUND, call_seed
from specgen1c.texts import DONE_1, ROUND_1, Texts, numbered, round_instructions
from specgen1c.view import render

VERDICT_KEYS = ("klass", "verdict", "m1_pass", "step5_ran", "diagnostics")  # T2's, kept on a revision's call
_UNSHOWN = ("intent", "name")  # brief §5: the object is shown without them; the round writes them afresh


@dataclass(frozen=True)
class Current:
    """The object a round shows and the rules compare against: as parsed (step 1), as checked, its list under T2."""

    parsed: dict[str, Any]
    checked: Checked
    listed: PartsList | None
    standing: Standing


@dataclass(frozen=True)
class Look:
    """What every round of one sample is made with."""

    post: host.Post
    clock: host.Clock
    engine: Engine
    decoding: Mapping[str, Any]
    pack: Pack
    texts: Texts
    arm: Arm
    inst: Instrument
    arms_yaml: Mapping[str, Any]
    view: str  # the view a round shows (view.VERSIONS), the one the run's pipeline names (O181)


@dataclass(frozen=True)
class Rounds:
    """A finished loop: the round calls' records, in order, and the kept revision's round (0: none was kept)."""

    calls: tuple[dict[str, Any], ...]
    scored_round: int


def check_arm(arm: Arm) -> None:
    """T2's and T3's texts and schemas are B3's form: a local r1 arm with corner-and-size boxes (H3), judged by its
    flags. A hosted arm's schema would be held on this side (O110), which these loops don't do."""
    if arm.hosted or arm.form != R1 or not arm.h3:
        raise ValueError(f"T2 and T3 run a local r1 arm with corner-and-size boxes (H3), not {arm.name}")


def m2_flags(c: Checked, meta: Mapping[str, Any]) -> frozenset[str]:
    """Stage 1's M2 flags that hold, for an object passing M1, built as ``outcomes._degenerate`` builds them."""
    if not c.m1_pass:
        return frozenset()
    spec = c.spec
    prims = None if spec is None else protocol.authored(spec)
    s = score.Sample("", "", "", "", 0, protocol.Verdict(protocol.ACCEPTED), None, prims, "", 0, 0, 0.0, meta)
    return frozenset(name for name, on in s.degenerate.items() if on)


def standing(c: Checked, counts: Sequence[Fault], meta: Mapping[str, Any]) -> Standing:
    return Standing(c.m1_pass, m2_flags(c, meta), len(c.rule_faults), len(counts))


def current(
    text: str, c: Checked, listed: PartsList | None, counts: Sequence[Fault], meta: Mapping[str, Any]
) -> Current:
    """The object an attempt or a kept revision leaves standing, from the r1 text its check read."""
    klass, parsed = read(text, "stop", grammar=True)
    if klass is not None or parsed is None or not c.m1_pass or c.converted is None:
        raise ValueError("a round shows only an object that passed M1, from the text its check read")
    return Current(parsed, c, listed, standing(c, counts, meta))


def object_text(parsed: Mapping[str, Any], *, t2: bool) -> str:
    """The object in the arm's form, without ``intent`` or ``name``, one primitive per line (N-4). Under T2 it is
    ``r1p``: the list is shown apart, so ``parts`` is left out too."""
    if t2:
        head = {"format": "r1p"}
    else:
        head = {k: parsed[k] for k in R1_KEY_ORDER if k in parsed and k not in (*_UNSHOWN, "primitives")}
    prims = ",\n".join(generate.compact(p) for p in parsed.get("primitives", []))
    return generate.compact(head)[:-1] + ',"primitives":[\n' + prims + "\n]}"


def round_messages(look: Look, prompt: str, now: Current, history: Sequence[str]) -> list[dict[str, str]]:
    """A round's two turns, built from state (brief §5). T2 is on exactly when the object has a list."""
    h = look.texts.headings
    t2 = now.listed is not None
    blocks = [look.pack.user_template.format(prompt=prompt)]
    if now.listed is not None:
        blocks.append(h["parts"] + "\n" + numbered(now.listed, look.texts.round_part_line))
    tol = look.inst.contact_tolerance_um
    assert now.checked.converted is not None
    blocks.append(h["object"] + "\n" + object_text(now.parsed, t2=t2))
    blocks.append(h["view"] + "\n" + render(look.view, now.checked.converted, tol=tol, listed=now.listed))
    if history:
        blocks.append(h["history"] + "\n" + "\n".join(history))
    system = round_instructions(look.pack, look.texts, look.arm, t2=t2)
    return [{"role": "system", "content": system}, {"role": "user", "content": "\n\n".join(blocks)}]


def round_grammar(look: Look, *, t2: bool) -> dict[str, Any]:
    """The arm's reply form (``round-1`` under T2) or ``done-1``, under one grammar."""
    form = look.texts.schemas[ROUND_1] if t2 else look.pack.schema(look.arm)
    return {"anyOf": [form, look.texts.schemas[DONE_1]]}


# --- a round's reply -------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Judged:
    """A round's reply as read: its kind and standing for the rules, the list's refusal or the check and its list
    faults for the record, and, for a revision that passed M1, the object it would leave standing."""

    reply: RoundReply
    refused: Fault | None = None
    checked: Checked | None = None
    counts: tuple[Fault, ...] = ()
    revised: Current | None = None


def _revision(
    text: str, c: Checked, *, listed: PartsList | None, counts: Sequence[Fault], meta: Mapping[str, Any]
) -> Judged:
    st = standing(c, counts, meta)
    revised = current(text, c, listed, counts, meta) if c.m1_pass else None
    return Judged(RoundReply("revision", st), checked=c, counts=tuple(counts), revised=revised)


def _judge_t2(
    look: Look, parsed: Mapping[str, Any], *, meta: Mapping[str, Any], warn: listcall.Warn, prompt: str, seed: int
) -> Judged:
    """A ``round-1`` revision: its list first, held to the list call's refusals; then its ``r1p`` object on it."""
    _, verdict = judge_list(generate.compact({"format": "parts-1", "parts": parsed.get("parts")}), "stop")
    if isinstance(verdict, Fault):
        if verdict.code == listcall.BUDGET:
            warn(listcall.budget_warning(verdict, prompt=prompt, seed=seed))
        return Judged(RoundReply(LIST_REFUSED), refused=verdict)
    on = listcheck.check_on_list(
        generate.compact(_as_r1p(parsed)), "stop", verdict, arm=look.arm, inst=look.inst, arms_yaml=look.arms_yaml
    )
    return _revision(on.text, on.checked, listed=verdict, counts=on.counts, meta=meta)


def _as_r1p(parsed: Mapping[str, Any]) -> dict[str, Any]:
    """A ``round-1`` reply's object as T2's geometry call writes it: ``r1p``, its list left out, every other key kept
    as written, so steps 1 to 5 judge a missing or extra key. Any other reply goes on whole, and ``insert`` drops
    its ``parts``, so step 2 refuses it as it refuses a geometry reply that isn't ``r1p``."""
    if parsed.get("format") != ROUND_1:
        return dict(parsed)
    return {"format": "r1p", **{k: v for k, v in parsed.items() if k not in ("format", "parts")}}


def judge(
    look: Look,
    content: str,
    finish: str | None,
    *,
    t2: bool,
    meta: Mapping[str, Any],
    warn: listcall.Warn,
    prompt: str,
    seed: int,
) -> Judged:
    """``done`` (exactly ``{"format": "done-1"}``), ``unread`` (step 1 fails: truncated, an overflow, unparsed; or a
    ``done-1`` with any other key), or a revision, checked."""
    klass, parsed = read(content, finish, grammar=True)
    if klass is not None:
        return Judged(RoundReply(UNREAD))
    assert parsed is not None
    if parsed.get("format") == DONE_1:
        return Judged(RoundReply(DONE if parsed == {"format": DONE_1} else UNREAD))
    if t2:
        return _judge_t2(look, parsed, meta=meta, warn=warn, prompt=prompt, seed=seed)
    c = check_attempt(content, finish, arm=look.arm, grammar=True, inst=look.inst, arms_yaml=look.arms_yaml)
    return _revision(content, c, listed=None, counts=(), meta=meta)


# --- the loop --------------------------------------------------------------------------------------------------------


def _record(call: Call, k: int, found: str, j: Judged, arm: Arm) -> dict[str, Any]:
    rec = {**call.record(role=ROUND, round_=k, attempt=0), "outcome": found}
    if j.checked is None:
        rec["faults"] = feedback_1b.as_records([j.refused] if j.refused else [])
        return rec
    stage1b = loop.attempt_record(
        attempt=0, seed=call.seed, reply=call.reply(), wall_s=call.wall_s, c=j.checked, arm=arm
    )
    rec.update({key: stage1b[key] for key in VERDICT_KEYS})
    rec["faults"] = [*stage1b["faults"], *feedback_1b.as_records(j.counts)]
    return rec


def run_rounds(
    look: Look,
    *,
    prompt: str,
    seed: int,
    start: Current,
    meta: Mapping[str, Any],
    warn: listcall.Warn = listcall.stderr,
) -> Rounds:
    """Up to 3 rounds on an object that passed M1, each one call at its round's seed (brief §5)."""
    check_arm(look.arm)
    if not start.standing.m1_pass:
        raise ValueError("the loop runs only on a sample whose scored attempt passed M1 (brief §5)")
    now, kept = start, 0
    outcomes: list[str] = []
    history: list[str] = []
    records: list[dict[str, Any]] = []
    for k in range(1, rounds.ROUNDS + 1):
        t2 = now.listed is not None
        messages = round_messages(look, prompt, now, history)
        s = call_seed(seed, ROUND, round_k=k)
        body = request.body(
            messages=messages, seed=s, engine=look.engine, decoding=look.decoding, schema=round_grammar(look, t2=t2)
        )
        call = host.call(look.post, body, clock=look.clock)
        finish = "length" if call.context_overflow else call.finish  # an overflow is a truncated reply, as in T2
        j = judge(look, call.content, finish, t2=t2, meta=meta, warn=warn, prompt=prompt, seed=seed)
        found = rounds.outcome(now.standing, j.reply)
        records.append(_record(call, k, found, j, look.arm))
        outcomes.append(found)
        if found == rounds.KEPT:
            assert j.revised is not None
            now, kept = j.revised, k
        if found in feedback.ROUND_OUTCOMES:
            history.append(feedback.history_line(k, found))
        if rounds.ended(outcomes):
            return Rounds(tuple(records), kept)
    raise AssertionError("the third round always ends the loop")  # pragma: no cover - rounds.ended holds at ROUNDS
