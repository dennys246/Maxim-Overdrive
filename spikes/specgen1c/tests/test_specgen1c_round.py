"""T3's round calls (brief §5; plan step 4), on a scripted fake model: the loop runs only after an M1 pass, ends at
``done``, an unread reply or round 3, keeps only what ``rounds.replaces`` allows, records each round's message digest,
and never lowers M1 or a C1 candidate. No test calls a model."""

from __future__ import annotations

import dataclasses
import json
import os
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import protocol
import pytest
import score
import test_specgen1c_t2 as t2t
from _support1c import INST, listed, parts_text
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st
from specgen1b import loop
from specgen1b.check import Checked, check_attempt
from specgen1c import calls, feedback, grids, listcall, listcheck, round, rounds, seeds, t2, texts
from specgen1c.parts import PartsList, check_list, insert
from specgen1c.view import VIEW_1, VIEW_1A, render
from test_specgen1c_rounds import _c1

Model, answer, run, SEED, META = t2t.Model, t2t.answer, t2t.run, t2t.SEED, t2t.META
STOOL, SEAT, LEG_A, LEG_B = t2t.STOOL, t2t.SEAT, t2t.LEG_A, t2t.LEG_B
LIST = answer(parts_text(*STOOL))
GOOD = answer(t2t.r1p(SEAT, LEG_A, LEG_B))
DONE = answer(json.dumps({"format": "done-1"}))


def round1(parts: list[dict[str, Any]], *prims: dict[str, Any]) -> str:
    return json.dumps(
        {"format": "round-1", "parts": parts, "intent": "a stool", "name": "stool", "primitives": list(prims)}
    )


SAME = answer(round1(STOOL, SEAT, LEG_A, LEG_B))
TALL_B = t2t.hbox([36, 0, 0], [4, 40, 32], 1)  # the second leg 2 cm into the seat
WORSE = answer(round1(STOOL, SEAT, LEG_A, TALL_B))  # parts_overlap: one more step 5 fault, M1 still passed
SHORT = answer(round1(STOOL, SEAT, LEG_A))  # one leg short of its count: one more list fault
REFUSED = answer(round1([listed("seat", ["floor"]), listed("seat", ["floor"])], SEAT))  # parts_ref
BROKEN = answer(round1(STOOL))  # no primitives: plan_ref at step 3, so it fails M1
FLOATING = answer(round1(STOOL, SEAT, LEG_A, t2t.hbox([20, 60, 5], [4, 4, 10], 1)))  # the second leg hangs
UNREAD = answer('{"format": "round-1", "parts": [', finish="length")
ALONE = [listed("seat", ["floor"], 1, "seat")]
SINGLE = answer(round1(ALONE, t2t.hbox([0, 0, 0], [40, 40, 4], 0)))  # one primitive: a_single unless single_ok
APART = [listed("seat", ["floor"], 1, "seat"), listed("base", ["floor"], 1, "base")]
TWO_ON_FLOOR = answer(round1(APART, t2t.hbox([0, 0, 0], [40, 40, 4], 0), t2t.hbox([60, 0, 0], [10, 10, 10], 1)))
R1P_WORSE = answer(t2t.r1p(SEAT, LEG_A, TALL_B))  # a geometry attempt that passes M1 with one step 5 fault
R1P_SHORT = answer(t2t.r1p(SEAT, LEG_A))  # one that passes M1 one leg short: a list fault
BAD = answer("not json")
STEEL = {**LEG_A, "material": "steel"}, {**LEG_B, "material": "steel"}


def looped(*rounds_answers: tuple[int, bytes]) -> t2.Sample:
    return run(Model(LIST, GOOD, *rounds_answers), rounds=True)


def run_row(model: t2t.Model, row: Mapping[str, Any]) -> t2.Sample:
    """T3 on a prompt row other than the stool's own, as stage 1's prompts carry ``single_ok`` and ``expect``."""
    sample = t2.run_sample(t2t.setting(model, rounds=True), row=row, seed=SEED)
    assert model.answers == [], "every scripted answer is used"
    return sample


def roles(sample: t2.Sample) -> list[tuple[str, int | None]]:
    return [(c["role"], c["round"]) for c in sample.calls]


def outcomes(sample: t2.Sample) -> list[str]:
    return [c["outcome"] for c in sample.calls if c["role"] == "round"]


# --- when the loop runs, and when it ends ----------------------------------------------------------------------------


def test_the_loop_runs_only_on_a_sample_whose_scored_attempt_passed_m1() -> None:
    """A geometry call that never passes M1 makes no round call; nor does a list that never passes."""
    sample = run(Model(LIST, *[answer("not json")] * (seeds.RETRIES + 1)), rounds=True)
    assert "round" not in [c["role"] for c in sample.calls]
    t2t.held_as_a_record(sample)


def test_the_loop_is_off_unless_t3_is_on() -> None:
    sample = run(Model(LIST, GOOD))
    assert roles(sample) == [("list", None), ("geometry", None)]


def test_done_ends_the_loop_and_the_attempt_stays_scored() -> None:
    sample = looped(DONE)
    assert roles(sample)[-1] == ("round", 1)
    assert outcomes(sample) == ["done"]
    assert sample.scored == 1
    t2t.held_as_a_record(sample)


def test_an_unread_reply_ends_the_loop() -> None:
    sample = looped(UNREAD)
    assert outcomes(sample) == ["unread"]
    assert sample.scored == 1
    t2t.held_as_a_record(sample)


def test_a_round_past_the_context_is_unread_and_ends_the_loop() -> None:
    sample = looped(t2t.overflow())
    assert outcomes(sample) == ["unread"]
    assert sample.calls[2]["context_overflow"] is True
    assert sample.scored == 1
    t2t.held_as_a_record(sample)


def test_the_loop_ends_after_round_3() -> None:
    sample = looped(WORSE, WORSE, WORSE)
    assert outcomes(sample) == ["not_kept"] * 3
    assert sample.scored == 1
    t2t.held_as_a_record(sample)


# --- what is kept ----------------------------------------------------------------------------------------------------


def test_a_revision_rounds_replaces_allows_is_kept_and_scored() -> None:
    sample = looped(SAME, DONE)
    assert outcomes(sample) == ["kept", "done"]
    assert sample.scored == 2  # list, geometry, round 1
    geometry, kept = sample.calls[1], sample.calls[2]
    assert {k: kept[k] for k in round.VERDICT_KEYS} == {k: geometry[k] for k in round.VERDICT_KEYS}  # one object
    assert kept["m1_pass"] is True
    t2t.held_as_a_record(sample)


def test_a_revision_is_compared_with_the_kept_revision_not_the_start() -> None:
    """Every attempt has a step 5 fault; round 1 clears it and is kept; round 2 brings it back and is not kept."""
    sample = run(Model(LIST, *[R1P_WORSE] * (seeds.RETRIES + 1), SAME, WORSE, DONE), rounds=True)
    assert outcomes(sample) == ["kept", "not_kept", "done"]
    assert sample.scored == 5  # list, four geometry attempts, round 1
    t2t.held_as_a_record(sample)


def test_the_rounds_start_from_the_scored_attempt_not_the_last() -> None:
    """Attempt 0 passes M1 with a step 5 fault and the retries don't parse: stage 1b scores attempt 0, and the loop
    runs on it."""
    sample = run(Model(LIST, R1P_WORSE, BAD, BAD, BAD, DONE), rounds=True)
    assert outcomes(sample) == ["done"]
    assert sample.scored == 1
    t2t.held_as_a_record(sample)


def test_the_start_s_list_faults_count() -> None:
    """Every attempt is a leg short (a list fault): a revision with the same fault is not worse, so it is kept."""
    sample = run(Model(LIST, *[R1P_SHORT] * (seeds.RETRIES + 1), SHORT, DONE), rounds=True)
    assert outcomes(sample) == ["kept", "done"]
    assert sample.scored == 5


def test_a_worse_revision_a_short_one_and_a_broken_one_are_not_kept() -> None:
    sample = looped(WORSE, SHORT, BROKEN)
    assert outcomes(sample) == ["not_kept", "not_kept", "failed_m1"]
    assert sample.scored == 1
    worse, short = sample.calls[2], sample.calls[3]
    assert [f["code"] for f in worse["faults"]] == ["parts_overlap"]
    assert [f["code"] for f in short["faults"]] == ["parts_count"]
    t2t.held_as_a_record(sample)


def test_a_refused_revised_list_is_not_checked_further_and_the_loop_goes_on() -> None:
    sample = looped(REFUSED, DONE)
    assert outcomes(sample) == ["list_refused", "done"]
    refused = sample.calls[2]
    assert [(f["code"], f["cause"]) for f in refused["faults"]] == [("parts_ref", "duplicate_name")]
    assert "m1_pass" not in refused
    t2t.held_as_a_record(sample)


def test_a_revised_list_over_budget_warns_as_the_list_call_does(capsys: pytest.CaptureFixture[str]) -> None:
    """O164's loud warning and its count reach a round's revised list too (plan step 4, N6)."""
    many = [listed(f"p{i}", ["floor"]) for i in range(13)]
    sample = looped(answer(round1(many, SEAT)), DONE)
    assert outcomes(sample) == ["list_refused", "done"]
    assert "warning: parts_budget (parts) at 'a small stool', seed 7: the list asks for 13" in capsys.readouterr().err
    assert listcall.budget_refusals(sample.calls) == 1
    t2t.held_as_a_record(sample)


def test_a_revision_that_gains_an_m2_flag_is_not_kept() -> None:
    """A one-primitive seat on the floor: its list and checks pass, but stage 1's ``a_single`` flag is new."""
    alone = [listed("seat", ["floor"], 1, "seat")]
    sample = looped(answer(round1(alone, t2t.hbox([0, 0, 0], [40, 40, 4], 0))), DONE)
    assert outcomes(sample) == ["not_kept", "done"]
    assert sample.calls[2]["m1_pass"] is True
    assert sample.calls[2]["faults"] == []
    assert sample.scored == 1


def test_the_prompt_s_row_reaches_the_m2_flags() -> None:
    """``single_ok`` clears ``a_single``; an ``expect`` of two materials flags an all-wood object, at the start and
    on a revision alike."""
    assert outcomes(run_row(Model(LIST, GOOD, SINGLE, DONE), {**META, "single_ok": True})) == ["kept", "done"]
    two = {**META, "expect": ["wood", "steel"]}
    assert outcomes(run_row(Model(LIST, GOOD, SAME, DONE), two)) == ["kept", "done"]  # flagged at the start too
    steel = answer(t2t.r1p(SEAT, *STEEL))
    assert outcomes(run_row(Model(LIST, steel, SAME, DONE), two)) == ["not_kept", "done"]  # b_one_material is new


def test_a_revision_that_trades_an_overlap_for_a_floating_leg_is_not_kept() -> None:
    """Every attempt has a step 5 overlap; the revision clears it, but its second leg hangs (``c_floating``, which
    passes M1: ``plan_rest`` holds a part up by any one of its primitives). A new flag outweighs a fault gone."""
    sample = run(Model(LIST, *[R1P_WORSE] * (seeds.RETRIES + 1), FLOATING, DONE), rounds=True)
    assert outcomes(sample) == ["not_kept", "done"]
    assert sample.calls[-2]["m1_pass"] is True
    assert sample.scored == 4  # the last geometry attempt, as stage 1b scores equal attempts


def _raw(reply: tuple[int, bytes]) -> str:
    content: str = json.loads(reply[1])["choices"][0]["message"]["content"]
    return content


def test_the_m2_flags_are_stage_1_s_degenerate_rule_flag_by_flag() -> None:
    """``round.m2_flags`` names the flags stage 1's ``score.Sample.degenerate`` raises (as ``outcomes._degenerate``
    builds it), gated on M1, for each row's rule."""
    raws = [_raw(SINGLE), _raw(GOOD), t2t.r1p(SEAT, *STEEL), _raw(FLOATING), _raw(BROKEN), t2t.r1p(SEAT)]
    raised: set[str] = set()
    for row in ROWS.values():
        for raw in raws:
            c = _checked(raw)[0]
            flags = round.m2_flags(c, row)
            assert flags == _derived(raw, row).m2_flags
            assert c.m1_pass or flags == frozenset()  # a seat alone on the stool's list fails M1 with a spec
            raised |= flags
    assert raised == {"a_single", "b_one_material", "c_floating"}  # every flag is reached


def test_a_done_reply_with_another_key_is_unread() -> None:
    """Only ``{"format": "done-1"}`` is done; a reply in neither form reads as unread (O110's schema break)."""
    sample = looped(answer(json.dumps({"format": "done-1", "why": "it is fine"})))
    assert outcomes(sample) == ["unread"]
    assert sample.scored == 1


@pytest.mark.parametrize(
    "reply",
    [
        {**json.loads(round1(STOOL, SEAT, LEG_A, LEG_B)), "extra": 1},
        {**json.loads(round1(STOOL, SEAT, LEG_A, LEG_B)), "format": "r1p"},
        {**json.loads(round1(STOOL, SEAT, LEG_A, LEG_B)), "format": "r1"},
    ],
    ids=["extra_key", "r1p", "r1"],
)
def test_a_revision_off_its_form_fails_m1_as_a_geometry_reply_would(reply: dict[str, Any]) -> None:
    """The reply goes to steps 1 to 5 whole (``round-1`` read as ``r1p``), never rebuilt from the keys it should
    have, so a form fault the geometry call refuses is refused here too."""
    sample = looped(answer(json.dumps(reply)), DONE)
    assert outcomes(sample) == ["failed_m1", "done"]
    assert sample.calls[2]["m1_pass"] is False


def test_a_kept_revision_s_list_is_the_one_the_next_round_shows() -> None:
    renamed = [listed("top", ["legs"], 1, "seat"), listed("legs", ["floor"], 2, "leg")]
    model = Model(LIST, GOOD, answer(round1(renamed, SEAT, LEG_A, LEG_B)), DONE)
    sample = run(model, rounds=True)
    assert outcomes(sample) == ["kept", "done"]
    second = model.bodies[3]["messages"][1]["content"]
    assert "0: top (seat)" in second
    assert "0: seat (seat)" not in second


# --- what a round sends ----------------------------------------------------------------------------------------------


def _listed() -> PartsList:
    got = check_list(parts_text(*STOOL), "stop")
    assert isinstance(got, PartsList)
    return got


def test_a_round_is_a_fresh_conversation_built_from_state() -> None:
    """System: the round's rules and goal. User: prompt, list, the object without intent or name one primitive per
    line, its view, and the history lines in feedback.yaml's words."""
    model = Model(LIST, GOOD, WORSE, DONE)
    run(model, rounds=True)
    first, second = model.bodies[2], model.bodies[3]
    assert [m["role"] for m in first["messages"]] == ["system", "user"]
    assert first["messages"][0]["content"] == texts.round_instructions(t2t.PACK, t2t.TEXTS, t2t.B3, t2=True)
    user = first["messages"][1]["content"]
    h = t2t.TEXTS.headings
    listed_ = _listed()
    text = insert(t2t.r1p(SEAT, LEG_A, LEG_B), listed_, grammar=True)
    c = check_attempt(text, "stop", arm=t2t.B3, grammar=True, inst=INST, arms_yaml=t2t.ARMS_YAML)
    assert c.converted is not None
    shown = (
        '{"format":"r1p","primitives":[\n'
        + ",\n".join(json.dumps(p, separators=(",", ":")) for p in (SEAT, LEG_A, LEG_B))
        + "\n]}"
    )
    view = render(VIEW_1, c.converted, tol=INST.contact_tolerance_um, listed=listed_)
    assert user == "\n\n".join([
        "Design: a small stool",
        h["parts"] + "\n" + texts.numbered(listed_, t2t.TEXTS.round_part_line),
        h["object"] + "\n" + shown,
        h["view"] + "\n" + view,
    ])  # fmt: skip
    assert '"intent"' not in user
    assert '"name"' not in user
    assert second["messages"][1]["content"].endswith(h["history"] + "\n" + feedback.history_line(1, "not_kept"))


def test_the_history_holds_one_line_per_earlier_round_in_order() -> None:
    """A refused list gets its line too (brief §5; ``feedback.ROUND_OUTCOMES``)."""
    model = Model(LIST, GOOD, REFUSED, WORSE, DONE)
    run(model, rounds=True)
    lines = [feedback.history_line(1, "list_refused"), feedback.history_line(2, "not_kept")]
    assert model.bodies[4]["messages"][1]["content"].endswith(t2t.TEXTS.headings["history"] + "\n" + "\n".join(lines))


def test_each_round_is_one_call_at_its_seed_under_the_form_or_done_grammar() -> None:
    model = Model(LIST, GOOD, WORSE, WORSE, DONE)
    run(model, rounds=True)
    sent = model.bodies[2:]
    assert [b["seed"] for b in sent] == [seeds.call_seed(SEED, "round", round_k=k) for k in (1, 2, 3)]
    grammar = {"anyOf": [t2t.TEXTS.schemas[texts.ROUND_1], t2t.TEXTS.schemas[texts.DONE_1]]}
    assert all(b["response_format"]["json_schema"]["schema"] == grammar for b in sent)


def test_each_round_records_its_message_digest() -> None:
    model = Model(LIST, GOOD, SAME, DONE)
    sample = run(model, rounds=True)
    for body, call in zip(model.bodies[2:], sample.calls[2:], strict=True):
        assert call["messages_digest"] == calls.messages_digest(body["messages"])


# --- the loop never lowers M1 or a C1 candidate ----------------------------------------------------------------------


MENU = {"done": DONE, "unread": UNREAD, "same": SAME, "worse": WORSE, "short": SHORT, "refused": REFUSED,
        "broken": BROKEN, "single": SINGLE, "two_on_floor": TWO_ON_FLOOR, "floating": FLOATING}  # fmt: skip
STARTS = {"clean": [GOOD], "step5": [R1P_WORSE] * (seeds.RETRIES + 1), "short": [R1P_SHORT] * (seeds.RETRIES + 1),
          "steel": [answer(t2t.r1p(SEAT, *STEEL))]}  # fmt: skip
ROWS = {"stool": META, "single_ok": {**META, "single_ok": True}, "two": {**META, "expect": ["wood", "steel"]}}


def _checked(raw: str) -> tuple[Checked, PartsList]:
    """A geometry or round reply as stage 1b checks it, re-derived beside the code under test: the r1p object on
    its own list (the start's, or the revision's)."""
    reply = json.loads(raw)
    listed_ = (
        _listed()
        if reply["format"] == "r1p"
        else check_list(json.dumps({"format": "parts-1", "parts": reply["parts"]}), "stop")
    )
    assert isinstance(listed_, PartsList)
    obj = {"format": "r1p", **{k: v for k, v in reply.items() if k not in ("format", "parts")}}
    checked = check_attempt(insert(json.dumps(obj), listed_, grammar=True), "stop", arm=t2t.B3, grammar=True,
                            inst=INST, arms_yaml=t2t.ARMS_YAML)  # fmt: skip
    return checked, listed_


def _derived(raw: str, row: Mapping[str, Any]) -> rounds.Standing:
    """A reply's standing: stage 1b's check and list check, and stage 1's flags from ``score``."""
    checked, listed_ = _checked(raw)
    prims = None if checked.spec is None else protocol.authored(checked.spec)
    sample = score.Sample("", "", "", "", 0, protocol.Verdict(protocol.ACCEPTED), None, prims, "", 0, 0, 0.0, row)
    flags = frozenset(k for k, on in sample.degenerate.items() if on) if checked.m1_pass else frozenset()
    faults = len(listcheck.list_faults(listed_, checked))
    return rounds.Standing(checked.m1_pass, flags, len(checked.rule_faults), faults)


@settings(max_examples=80, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(st.sampled_from(sorted(STARTS)), st.sampled_from(sorted(ROWS)),
       st.lists(st.sampled_from(sorted(MENU)), min_size=3, max_size=3))  # fmt: skip
def test_the_loop_never_lowers_m1_or_a_c1_candidate(start_name: str, row_name: str, script: list[str]) -> None:
    """Over starts (clean, a step 5 fault, a list fault, flagged under some rows) and scripted replies, the scored
    object passes M1, is a C1 candidate whenever the attempt was, and is one ``rounds.replaces`` allows."""
    used: list[tuple[int, bytes]] = []
    for name in script:
        used.append(MENU[name])
        if name in ("done", "unread"):
            break
    row = ROWS[row_name]
    attempts = STARTS[start_name]
    sample = run_row(Model(LIST, *attempts, *used), row)
    geometry = [c for c in sample.calls if c["role"] == "geometry"]
    start = _derived(geometry[loop.scored(geometry)]["raw"], row)
    end = _derived(sample.calls[sample.scored or 0]["raw"], row)
    assert end.m1_pass
    assert _c1(end) or not _c1(start)
    assert rounds.replaces(start, end)
    t2t.held_as_a_record(sample)


# --- one text under two hash seeds -----------------------------------------------------------------------------------

_PROBE = """
import json, sys
sys.path[:0] = sys.argv[1:4]
import test_specgen1c_round as r
model = r.Model(r.LIST, r.GOOD, r.WORSE, r.REFUSED, r.SAME)
r.t2.run_sample(r.t2t.setting(model, rounds=True, view=sys.argv[4]), row=r.META, seed=r.SEED)
sys.stdout.write(json.dumps(model.bodies))
"""


@pytest.mark.parametrize("view", [VIEW_1, VIEW_1A])  # each view this code renders (rulings review T-N2)
def test_a_round_s_bodies_are_one_text_under_two_hash_seeds(tmp_path: Path, view: str) -> None:
    """Brief §5: no set or dict order reaches a round's text (its object, list, view, history and grammar). Two
    processes, PYTHONHASHSEED 1 and 2, and this one agree on every body of a three-round loop."""
    here_dir = Path(__file__).resolve().parent
    spikes = here_dir.parents[1]
    got = []
    for hash_seed in ("1", "2"):
        env = {
            "PATH": os.environ.get("PATH", ""),
            "HOME": str(tmp_path),
            "PYTHONPATH": str(spikes.parent / "src"),
            "PYTHONHASHSEED": hash_seed,
            "PYTHONDONTWRITEBYTECODE": "1",
        }
        done = subprocess.run(
            [sys.executable, "-c", _PROBE, str(spikes), str(spikes / "specgen"), str(here_dir), view],
            cwd=tmp_path,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        assert done.returncode == 0, done.stderr
        got.append(done.stdout)
    model = Model(LIST, GOOD, WORSE, REFUSED, SAME)
    t2.run_sample(t2t.setting(model, rounds=True, view=view), row=META, seed=SEED)
    assert got[0] == got[1] == json.dumps(model.bodies)


# --- without T2, and the loop's refusals -----------------------------------------------------------------------------


def _start(text: str, listed_: PartsList | None) -> round.Current:
    c = check_attempt(text, "stop", arm=t2t.B3, grammar=True, inst=INST, arms_yaml=t2t.ARMS_YAML)
    counts = listcheck.list_faults(listed_, c) if listed_ is not None else ()
    return round.current(text, c, listed_, counts, META)


def test_without_t2_a_round_shows_the_arm_s_own_form_and_reads_its_revision_as_stage_1b_s_attempt() -> None:
    """T3 on B3 alone: the object is r1 with its plan (no list shown), the grammar B3's own form or done-1."""
    r1 = insert(t2t.r1p(SEAT, LEG_A, LEG_B), _listed(), grammar=True)  # B3's r1, the plan written in
    model = Model(answer(r1), DONE)
    look = t2.look(t2t.setting(model))
    got = round.run_rounds(look, prompt="a small stool", seed=SEED, start=_start(r1, None), meta=META)
    assert [c["outcome"] for c in got.calls] == ["kept", "done"]
    assert got.scored_round == 1
    sent = model.bodies[0]
    grammar = {"anyOf": [t2t.PACK.schema(t2t.B3), t2t.TEXTS.schemas[texts.DONE_1]]}
    assert sent["response_format"]["json_schema"]["schema"] == grammar
    assert sent["messages"][0]["content"] == texts.round_instructions(t2t.PACK, t2t.TEXTS, t2t.B3, t2=False)
    user = sent["messages"][1]["content"]
    assert t2t.TEXTS.headings["parts"] not in user
    plan = json.loads(r1)["parts"]
    assert '{"format":"r1","parts":' + json.dumps(plan, separators=(",", ":")) + ',"primitives":[\n' in user
    assert '"intent"' not in user


def test_the_loop_refuses_an_arm_t2_and_t3_do_not_run() -> None:
    """``run_rounds`` holds the arm itself, as ``t2.run_sample`` does: a hosted arm's schema would be held on this
    side (O110), which the loop doesn't do."""
    text = insert(t2t.r1p(SEAT, LEG_A, LEG_B), _listed(), grammar=True)
    model = Model()
    look = dataclasses.replace(t2.look(t2t.setting(model)), arm=dataclasses.replace(t2t.B3, hosted=True))
    with pytest.raises(ValueError, match="local r1 arm"):
        round.run_rounds(look, prompt="a", seed=SEED, start=_start(text, _listed()), meta=META)
    assert model.bodies == []


def test_the_loop_refuses_an_object_that_did_not_pass_m1() -> None:
    text = insert(t2t.r1p(SEAT, LEG_A, LEG_B), _listed(), grammar=True)
    broken = check_attempt("not json", "stop", arm=t2t.B3, grammar=True, inst=INST, arms_yaml=t2t.ARMS_YAML)
    with pytest.raises(ValueError, match="passed M1"):
        round.current(text, broken, _listed(), (), META)
    start = _start(text, _listed())
    failed = round.Current(start.parsed, start.checked, start.listed, rounds.Standing(False, frozenset(), 0, 0))
    model = Model()
    with pytest.raises(ValueError, match="passed M1"):
        round.run_rounds(t2.look(t2t.setting(model)), prompt="a", seed=SEED, start=failed, meta=META)
    assert model.bodies == []


def test_a_round_shows_each_part_s_source_which_its_revised_list_writes_back() -> None:
    """O183 (step 4 review, Arch SF5): the round's list line carries source; the geometry call's doesn't."""
    model = Model(LIST, GOOD, DONE)
    run(model, rounds=True)
    user = model.bodies[2]["messages"][1]["content"]
    assert "0: seat (seat), source named, 1 or more primitives, on legs" in user
    assert "source" not in model.bodies[1]["messages"][-1]["content"]  # the geometry call's list


def test_a_round_shows_the_view_its_setting_names() -> None:
    """O181: the view is the setting's, which the pipeline names, never a constant of the round."""
    shown = {}
    for v in (VIEW_1, VIEW_1A):
        model = Model(LIST, GOOD, DONE)
        t2.run_sample(t2t.setting(model, rounds=True, view=v), row=META, seed=SEED)
        shown[v] = model.bodies[2]["messages"][1]["content"]
    assert grids.LEGEND in shown[VIEW_1]
    assert grids.LEGEND not in shown[VIEW_1A]


def test_round_one_s_goal_promises_no_history_it_lacks() -> None:
    """O183 (step 4 review, Arch NIT 1): round 1 shows no history, and its goal says so."""
    model = Model(LIST, GOOD, DONE)
    run(model, rounds=True)
    goal = " ".join(t2t.TEXTS.round_goal.split())
    assert "and, after the first round, what happened to your earlier revisions" in goal
    assert t2t.TEXTS.headings["history"] not in model.bodies[2]["messages"][1]["content"]
