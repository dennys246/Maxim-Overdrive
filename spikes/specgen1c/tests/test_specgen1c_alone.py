"""Stage 1b's loop alone, as stage 1c runs it (plan step 5): held to stage 1b's own ``loop.run_sample`` on the same
scripted replies. Given stage 1c's sentences (O165), stage 1b's loop must record every attempt as this one does, field
for field, and send the same conversation. No test calls a model."""

from __future__ import annotations

import dataclasses
import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import generate
import protocol
import pytest
from _support1c import INST, PACK_4, plan, r1
from specgen1b import feedback as feedback_1b
from specgen1b import loop
from specgen1b.arms import ARMS
from specgen1b.pack import read_pack
from specgen1c import alone, feedback, records, request
from specgen1c.engine import engine
from specgen1c.parts import PACK_5
from test_specgen1c_t2 import LEG_A, LEG_B, SEAT, TALL, Model, answer

ARMS_YAML = protocol.load_arms()
B3 = ARMS["B3"]
SEED = 0
ROW = {"text": "a small stool"}
STOOL = [plan("seat", [1], "seat"), plan("legs", ["floor"], "leg")]
GOOD = r1(STOOL, SEAT, LEG_A, LEG_B)
OVERLAP = r1(STOOL, SEAT, TALL, LEG_B)  # a step 5 fault, fed back under B3's H2
UNREAD = "not an object"
PROSE = f"Here it is: {GOOD}"
SCRIPTS: dict[str, list[str | tuple[str, str]]] = {
    "passes_first": [GOOD],
    "fault_then_pass": [OVERLAP, GOOD],
    "unread_then_fault_then_pass": [UNREAD, OVERLAP, GOOD],
    "never_passes": [UNREAD, OVERLAP, UNREAD, OVERLAP],
    # read as under a grammar (A3): refused, not extracted as A0 would
    "prose_around_an_object": [PROSE, GOOD],
    # round 1 Exec SF4: the scored attempt is the last M1 pass, not the last attempt
    "scored_is_not_the_last": [OVERLAP, UNREAD, UNREAD, UNREAD],
    # round 1 AW: a cut-off reply ends the sample, as stage 1b's loop does
    "truncated": [(GOOD[:30], "length")],
}
COMPARED = (
    "attempt", "seed", "raw", "finish", "context_overflow", "reasoning_chars", "prompt_tokens", "completion_tokens",
    "klass", "verdict", "m1_pass", "passes", "faults", "step5_ran", "diagnostics", "fed_back",
)  # fmt: skip


def setting(model: Model, pack_path: Path = PACK_5) -> alone.Setting:
    ticks = iter(range(1_000))
    return alone.Setting(
        post=model, clock=lambda: float(next(ticks)), engine=engine("engine-1"),
        decoding=request.decoding(ARMS_YAML, thinking=False), pack=read_pack(pack_path, INST), arm=B3, inst=INST,
        arms_yaml=ARMS_YAML,
    )  # fmt: skip


def stage1b(
    replies: Sequence[tuple[str, str]], pack_path: Path
) -> tuple[list[dict[str, Any]], list[list[dict[str, str]]]]:
    """Stage 1b's own loop on the same replies, and the conversation it sent each time."""
    queue, sent = list(replies), []

    def chat(body: dict[str, Any]) -> tuple[generate.Reply, float | None]:
        sent.append(body["messages"])
        text, finish = queue.pop(0)
        return generate.Reply(text, finish, 0, None, None, context_overflow=False), None

    out = loop.run_sample(
        chat, pack=read_pack(pack_path, INST), arm=B3, prompt_text=ROW["text"], seed=SEED, inst=INST,
        arms_yaml=ARMS_YAML,
    )  # fmt: skip
    assert queue == []
    return out, sent


@pytest.mark.parametrize("pack_path", [PACK_4, PACK_5], ids=["pack4", "pack5"])
@pytest.mark.parametrize("script", list(SCRIPTS))
def test_every_attempt_and_request_is_stage_1bs_loop_fed_stage_1cs_sentences(
    script: str, pack_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    replies = [r if isinstance(r, tuple) else (r, "stop") for r in SCRIPTS[script]]
    model = Model(*[answer(text, finish) for text, finish in replies])
    sample = alone.run_sample(setting(model, pack_path), row=ROW, seed=SEED)
    assert model.answers == [], "every scripted answer is used"
    monkeypatch.setattr(feedback_1b, "load_sentences", feedback.load_sentences_1b)  # stage 1b's loop, O165's words
    theirs, sent = stage1b(replies, pack_path)
    assert [{k: c[k] for k in COMPARED} for c in sample.calls] == [{k: t[k] for k in COMPARED} for t in theirs]
    assert sample.scored == loop.scored(theirs)
    assert [b["messages"] for b in model.bodies] == sent
    assert all(c["role"] == "geometry" and c["round"] is None for c in sample.calls)
    key = records.SampleKey("P", "sha256/c14n-1:" + "0" * 64, "0" * 64, "f01", SEED)
    rec = records.sample_record(key, {"stratum": "furniture"}, sample.calls, sample.scored)
    records.check_sample(json.loads(json.dumps(rec)), "the sample")
    records.check_mechanisms_ran(rec["calls"], alone.mechanisms(), "the sample")


def test_the_sentences_fed_back_are_stage_1cs_copy(monkeypatch: pytest.MonkeyPatch) -> None:
    """Stage 1c's copy, not stage 1b's frozen file: a copy whose closing is marked shows up in the turn fed back."""
    marked = dataclasses.replace(feedback.load_sentences_1b(), closing="MARKED.")
    monkeypatch.setattr(alone, "load_sentences_1b", lambda: marked)
    sample = alone.run_sample(setting(Model(answer(OVERLAP), answer(GOOD))), row=ROW, seed=SEED)
    assert sample.calls[0]["fed_back"].endswith(" MARKED.")


def test_each_request_is_stage_1cs_body_under_the_arms_schema() -> None:
    model = Model(answer(UNREAD), answer(GOOD))
    s = setting(model)
    alone.run_sample(s, row=ROW, seed=SEED)
    for attempt, body in enumerate(model.bodies):
        expected = request.body(
            messages=body["messages"], seed=SEED + 100 * attempt, engine=s.engine, decoding=s.decoding,
            schema=s.pack.schema(B3),
        )  # fmt: skip
        assert body == json.loads(json.dumps(expected))


def test_a_hosted_arm_is_refused_before_any_call() -> None:
    model = Model()
    with pytest.raises(ValueError, match="local arm"):
        dataclasses.replace(setting(model), arm=ARMS["C2"])
    assert model.bodies == []


def test_the_mechanisms_are_a_fresh_copy_naming_no_list_and_no_round() -> None:
    m = alone.mechanisms()
    assert m == {"t2": False, "t3": False, "view": None}
    m["t2"] = True
    assert alone.mechanisms()["t2"] is False
    records.check_mechanisms(alone.mechanisms(), "alone")


def test_an_instrument_whose_retries_differ_from_the_seed_schedules_is_refused() -> None:
    """Round 1 AW-7: the loop counts attempts by the seed schedule, which is stage 1b's instrument's."""
    model = Model()
    with pytest.raises(ValueError, match="seed schedule allows"):
        dataclasses.replace(setting(model), inst=dataclasses.replace(INST, retries=INST.retries + 1))
