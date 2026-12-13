"""T2's call (plan step 3): the list call's loop and the geometry loop on the list, driven by a scripted fake model.

No test calls a model: ``Model`` answers each POST from a script and keeps every request it was sent."""

from __future__ import annotations

import json
from collections.abc import Sequence
from typing import Any

import protocol
import pytest
from _support1c import INST, listed, parts_text
from specgen1b.arms import ARMS
from specgen1b.faults import Fault
from specgen1b.pack import read_pack
from specgen1c import feedback, listcall, records, request, seeds, t2, texts
from specgen1c.engine import engine
from specgen1c.parts import PACK_5, PartsList, check_list, judge_list, parts_schema

ARMS_YAML = protocol.load_arms()
B3 = ARMS["B3"]
PACK = read_pack(PACK_5, INST)
TEXTS = texts.read_texts(texts.TEXTS_5, PACK)
SEED = 7


def hbox(at: Sequence[int], size: Sequence[int], part: int) -> dict[str, Any]:
    """A box in B3's form (H3: corner and size)."""
    return {"part": part, "kind": "box", "at_cm": list(at), "size_cm": list(size), "material": "wood"}


STOOL = [listed("seat", ["legs"], 1, "seat"), listed("legs", ["floor"], 2, "leg")]
SEAT, LEG_A, LEG_B = hbox([0, 0, 30], [40, 40, 4], 0), hbox([0, 0, 0], [4, 40, 30], 1), hbox([36, 0, 0], [4, 40, 30], 1)


def r1p(*prims: dict[str, Any]) -> str:
    return json.dumps({"format": "r1p", "intent": "a stool", "name": "stool", "primitives": list(prims)})


def answer(content: str, finish: str = "stop") -> tuple[int, bytes]:
    body = {"choices": [{"message": {"content": content}, "finish_reason": finish}], "usage": None}
    return 200, json.dumps(body).encode()


class Model:
    """A scripted fake model: each POST gets the next answer, and its request body is kept."""

    def __init__(self, *answers: tuple[int, bytes]) -> None:
        self.answers = list(answers)
        self.bodies: list[dict[str, Any]] = []

    def __call__(self, path: str, data: bytes) -> tuple[int, bytes]:
        assert path == "/v1/chat/completions"
        self.bodies.append(json.loads(data))
        return self.answers.pop(0)


def setting(model: Model) -> t2.Setting:
    ticks = iter(range(1_000))
    return t2.Setting(
        post=model, clock=lambda: float(next(ticks)), engine=engine("engine-1"),
        decoding=request.decoding(ARMS_YAML, thinking=False), pack=PACK, texts=TEXTS, arm=B3, inst=INST,
        arms_yaml=ARMS_YAML, constrained=True,
    )  # fmt: skip


def run(model: Model) -> t2.Sample:
    sample = t2.run_sample(setting(model), prompt="a small stool", seed=SEED)
    assert model.answers == [], "every scripted answer is used"
    return sample


def held_as_a_record(sample: t2.Sample) -> None:
    """The sample passes the run record's own reader: roles, seeds in the schedule, the scored index."""
    key = records.SampleKey("T2", "sha256/c14n-1:" + "0" * 64, "0" * 64, "f01", SEED)
    rec = records.sample_record(key, {"stratum": "furniture"}, sample.calls, sample.scored)
    records.check_sample(json.loads(json.dumps(rec)), "the T2 sample")


# --- the list call ---------------------------------------------------------------------------------------------------


DUPLICATE = parts_text(listed("seat", ["floor"]), listed("seat", ["floor"]))


@pytest.mark.parametrize("reply", ["not a list", DUPLICATE], ids=["unread", "read_but_refused"])
def test_a_list_that_never_passes_makes_no_geometry_call_and_names_no_scored_object(reply: str) -> None:
    """A refused list that parsed (``written`` set) is still not handed to geometry."""
    model = Model(*[answer(reply)] * (seeds.RETRIES + 1))
    sample = run(model)
    assert [c["role"] for c in sample.calls] == ["list"] * (seeds.RETRIES + 1)
    assert sample.scored is None
    assert [b["seed"] for b in model.bodies] == [seeds.call_seed(SEED, "list", attempt=a) for a in range(4)]
    assert all(b["response_format"]["json_schema"]["schema"] == parts_schema() for b in model.bodies)
    held_as_a_record(sample)


def test_a_list_fault_is_fed_back_with_its_sentence_naming_the_part_as_written() -> None:
    twice = parts_text(listed("seat", ["floor"]), listed("seat", ["floor"]))
    model = Model(answer(twice), answer(parts_text(*STOOL)), answer(r1p(SEAT, LEG_A, LEG_B)))
    sample = run(model)
    written, fault = judge_list(twice, "stop")
    assert isinstance(fault, Fault)
    assert (fault.code, fault.cause) == ("parts_ref", "duplicate_name")
    first = sample.calls[0]
    assert first["passes"] is False
    assert first["faults"] == [fault.record()]
    assert first["fed_back"] == feedback.list_message(fault, written)
    assert "seat" in first["fed_back"]  # named as the model wrote it
    assert model.bodies[1]["messages"][-2:] == [
        {"role": "assistant", "content": twice},
        {"role": "user", "content": first["fed_back"]},
    ]
    held_as_a_record(sample)


def test_a_truncated_list_ends_the_list_call() -> None:
    model = Model(answer(parts_text(*STOOL)[:20], finish="length"))
    sample = run(model)
    assert len(sample.calls) == 1
    assert sample.scored is None
    assert sample.calls[0]["faults"] == [Fault(0, "parts_read", "truncated", ()).record()]


def test_a_truncated_geometry_reply_ends_the_geometry_call() -> None:
    """Stage 1b's ending: a truncated reply is not retried (``loop.ends``)."""
    model = Model(answer(parts_text(*STOOL)), answer(r1p(SEAT, LEG_A, LEG_B)[:20], finish="length"))
    sample = run(model)
    assert [c["role"] for c in sample.calls] == ["list", "geometry"]
    assert sample.calls[1]["klass"] == protocol.TRUNCATED
    assert sample.calls[1]["fed_back"] is None
    held_as_a_record(sample)


def test_a_budget_refusal_warns_as_it_happens_and_is_counted_from_the_record() -> None:
    many = parts_text(*[listed(f"p{i}", ["floor"]) for i in range(13)])
    model = Model(answer(many), answer(parts_text(*STOOL)), answer(r1p(SEAT, LEG_A, LEG_B)))
    warned: list[str] = []
    got = listcall.run_list(
        model, clock=lambda: 0.0, engine=engine("engine-1"), decoding=request.decoding(ARMS_YAML, thinking=False),
        texts=TEXTS, prompt="a stool", seed=SEED, constrained=True, warn=warned.append,
    )  # fmt: skip
    assert warned == ["warning: parts_budget (parts): the list asks for 13, the limit is 12"]
    assert listcall.budget_refusals(got.calls) == 1
    assert got.listed is not None
    assert [p.name for p in got.listed.parts] == ["seat", "legs"]


def test_a_sample_s_budget_refusal_is_printed_on_stderr(capsys: pytest.CaptureFixture[str]) -> None:
    """On the shipped path (``t2.run_sample`` passes no ``warn``), the warning reaches stderr (O164: loud)."""
    many = parts_text(*[listed(f"p{i}", ["floor"]) for i in range(13)])
    sample = run(Model(answer(many), answer(parts_text(*STOOL)), answer(r1p(SEAT, LEG_A, LEG_B))))
    assert "warning: parts_budget (parts): the list asks for 13, the limit is 12" in capsys.readouterr().err
    assert listcall.budget_refusals(sample.calls) == 1
    held_as_a_record(sample)


# --- the geometry call on the list -----------------------------------------------------------------------------------


def test_the_inserted_r1_runs_steps_1_to_5_and_a_pass_is_scored() -> None:
    model = Model(answer(parts_text(*STOOL)), answer(r1p(SEAT, LEG_A, LEG_B)))
    sample = run(model)
    assert [c["role"] for c in sample.calls] == ["list", "geometry"]
    geometry = sample.calls[1]
    assert [geometry[k] for k in ("m1_pass", "passes", "step5_ran", "faults")] == [True, True, True, []]
    assert sample.scored == 1
    sent = model.bodies[1]
    assert sent["seed"] == seeds.call_seed(SEED, "geometry")
    assert sent["response_format"]["json_schema"]["schema"] == texts.r1p_schema(PACK)
    stool = check_list(parts_text(*STOOL), "stop")
    assert isinstance(stool, PartsList)
    assert sent["messages"] == texts.geometry_messages(PACK, TEXTS, B3, "a small stool", stool)
    held_as_a_record(sample)


def test_a_part_built_short_of_its_count_keeps_an_attempt_from_passing_and_is_fed_back_by_index_and_name() -> None:
    model = Model(answer(parts_text(*STOOL)), answer(r1p(SEAT, LEG_A)), answer(r1p(SEAT, LEG_A, LEG_B)))
    sample = run(model)
    short = sample.calls[1]
    assert short["m1_pass"] is True
    assert short["passes"] is False
    assert short["faults"] == [Fault(6, "parts_count", None, (("part", 1), ("count", 2), ("built", 1))).record()]
    assert short["fed_back"] == "parts_count: part 1 (legs) needs at least 2 primitives and has 1. " + (
        feedback.load_sentences_1b().closing
    )
    assert sample.scored == 2
    assert sample.calls[2]["passes"] is True
    held_as_a_record(sample)


def test_a_hosted_arm_is_refused() -> None:
    t = setting(Model())
    with pytest.raises(ValueError, match="hosted"):
        t2.run_sample(t2.Setting(**{**t.__dict__, "arm": ARMS["C2"]}), prompt="a stool", seed=SEED)
