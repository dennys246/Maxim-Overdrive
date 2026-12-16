"""T2's call (plan step 3): the list call's loop and the geometry loop on the list, driven by a scripted fake model.

No test calls a model: ``Model`` answers each POST from a script and keeps every request it was sent."""

from __future__ import annotations

import dataclasses
import json
from collections.abc import Sequence
from typing import Any

import generate
import protocol
import pytest
from _support1c import INST, listed, parts_text
from specgen1b.arms import ARMS
from specgen1b.faults import Fault
from specgen1b.pack import read_pack
from specgen1b.reply import R0
from specgen1c import feedback, listcall, records, request, seeds, t2, texts
from specgen1c.engine import engine
from specgen1c.parts import PACK_5, PartsList, check_list, judge_list, parts_schema
from specgen1c.view import VIEW_1, VIEW_1A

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
TALL = hbox([0, 0, 0], [4, 40, 32], 1)  # one leg, 2 cm into the seat: parts_overlap (step 5) and parts_count
HIGH = hbox([0, 0, 40], [40, 40, 4], 0)  # the seat 10 cm above the legs: plan_rest (part 0 on part 1)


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


META: dict[str, Any] = {"text": "a small stool"}  # its stage 1 row: no single_ok, no expected materials


def setting(model: Model, *, rounds: bool = False, view: str = VIEW_1) -> t2.Setting:
    ticks = iter(range(1_000))
    return t2.Setting(
        post=model, clock=lambda: float(next(ticks)), engine=engine("engine-1"),
        decoding=request.decoding(ARMS_YAML, thinking=False), pack=PACK, texts=TEXTS, arm=B3, inst=INST,
        arms_yaml=ARMS_YAML, rounds=rounds, view=view,
    )  # fmt: skip


def run(model: Model, *, rounds: bool = False) -> t2.Sample:
    sample = t2.run_sample(setting(model, rounds=rounds), row=META, seed=SEED)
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
        texts=TEXTS, prompt="a stool", seed=SEED, warn=warned.append,
    )  # fmt: skip
    assert warned == ["warning: parts_budget (parts) at 'a stool', seed 7: the list asks for 13, the limit is 12"]
    assert listcall.budget_refusals(got.calls) == 1
    assert got.listed is not None
    assert [p.name for p in got.listed.parts] == ["seat", "legs"]


def test_the_budget_count_counts_only_parts_budget_refusals() -> None:
    """A ``parts_ref`` list fault and a geometry fault beside one budget refusal: the count is 1 (review S4)."""
    many = parts_text(*[listed(f"p{i}", ["floor"]) for i in range(13)])
    model = Model(
        answer(DUPLICATE), answer(many), answer(parts_text(*STOOL)),
        answer(r1p(HIGH, LEG_A, LEG_B)), answer(r1p(SEAT, LEG_A, LEG_B)),
    )  # fmt: skip
    sample = run(model)
    codes = [f["code"] for c in sample.calls for f in c["faults"]]
    assert codes == ["parts_ref", "parts_budget", "plan_rest"]
    assert listcall.budget_refusals(sample.calls) == 1
    held_as_a_record(sample)


def test_the_budget_warning_names_a_long_prompt_by_its_escaped_start() -> None:
    """At most 40 characters of the prompt, a newline and quotes escaped, so one warning is one line (delta 2, N-1)."""
    fault = Fault(0, "parts_budget", "parts", (("count", 13), ("limit", 12)))
    prompt = 'a "tall"\nbookshelf with six shelves and a door that opens left'
    line = listcall.budget_warning(fault, prompt=prompt, seed=2)
    assert line == (
        "warning: parts_budget (parts) at 'a \"tall\"\\nbookshelf with six shelves and ', seed 2: "
        "the list asks for 13, the limit is 12"
    )
    assert "\n" not in line


def test_a_sample_s_budget_refusal_is_printed_on_stderr(capsys: pytest.CaptureFixture[str]) -> None:
    """On the shipped path (``t2.run_sample`` passes no ``warn``), the warning reaches stderr (O164: loud)."""
    many = parts_text(*[listed(f"p{i}", ["floor"]) for i in range(13)])
    sample = run(Model(answer(many), answer(parts_text(*STOOL)), answer(r1p(SEAT, LEG_A, LEG_B))))
    assert (
        "warning: parts_budget (parts) at 'a small stool', seed 7: the list asks for 13, the limit is 12"
        in capsys.readouterr().err
    )
    assert listcall.budget_refusals(sample.calls) == 1
    held_as_a_record(sample)


# --- the geometry call on the list -----------------------------------------------------------------------------------


def test_the_inserted_r1_runs_steps_1_to_5_and_a_pass_is_scored() -> None:
    model = Model(answer(parts_text(*STOOL)), answer(r1p(SEAT, LEG_A, LEG_B)))
    sample = run(model)
    assert [c["role"] for c in sample.calls] == ["list", "geometry"]
    geometry = sample.calls[1]
    assert [geometry[k] for k in ("m1_pass", "passes", "step5_ran", "faults")] == [True, True, True, []]
    # the world's verdict, kept as stage 1b records it: a 4 cm seat is too small for the world, which passes M1 (D34)
    assert (geometry["verdict"]["klass"], geometry["verdict"]["code"]) == ("refused", "too_small")
    assert geometry["diagnostics"] == {"components": 1, "com_over_base": True}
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


def test_a_stage_1b_fault_is_fed_back_in_stage_1c_s_sentences_and_the_conversation_grows() -> None:
    """The geometry turn speaks O165's corrected sentences (``load_sentences_1b``), not stage 1b's (review S1)."""
    model = Model(answer(parts_text(*STOOL)), answer(r1p(HIGH, LEG_A, LEG_B)), answer(r1p(SEAT, LEG_A, LEG_B)))
    sample = run(model)
    high = sample.calls[1]
    assert [f["code"] for f in high["faults"]] == ["plan_rest"]
    s1b = feedback.load_sentences_1b()
    sentence = s1b.fixed[("plan_rest", "part")].format(part=0, other=1)
    assert high["fed_back"] == f"plan_rest: {sentence} {s1b.closing}"
    assert model.bodies[2]["messages"][-2:] == [
        {"role": "assistant", "content": r1p(HIGH, LEG_A, LEG_B)},
        {"role": "user", "content": high["fed_back"]},
    ]
    assert sample.scored == 2
    held_as_a_record(sample)


def test_stage_1b_s_faults_come_before_the_count_in_one_turn() -> None:
    """The plan's order: stage 1b's faults, then each ``parts_count`` (delta 1, D1)."""
    model = Model(answer(parts_text(*STOOL)), answer(r1p(SEAT, TALL)), answer(r1p(SEAT, LEG_A, LEG_B)))
    sample = run(model)
    both = sample.calls[1]
    assert [f["code"] for f in both["faults"]] == ["parts_overlap", "parts_count"]
    assert both["fed_back"].index("parts_overlap:") < both["fed_back"].index("parts_count:")
    held_as_a_record(sample)


def test_a_fenced_geometry_reply_is_read_under_the_grammar_and_refused() -> None:
    """Every reply is read as A3, the whole reply, never A0's first object after fences (delta 1, D2)."""
    fenced = "Here:\n```json\n" + r1p(SEAT, LEG_A, LEG_B) + "\n```"
    sample = run(Model(answer(parts_text(*STOOL)), answer(fenced), answer(r1p(SEAT, LEG_A, LEG_B))))
    assert sample.calls[1]["klass"] == "parse_failure"
    assert sample.scored == 2
    held_as_a_record(sample)


def overflow() -> tuple[int, bytes]:
    """llama-server's answer to a request past its context."""
    return 400, json.dumps({"error": {"type": generate.OVERFLOW_TYPE, "message": "x"}}).encode()


def test_a_list_call_past_the_context_ends_the_list_call() -> None:
    """An overflow is a truncated reply, not a form fault to retry on a longer prompt (review S2)."""
    sample = run(Model(overflow()))
    assert len(sample.calls) == 1
    assert sample.calls[0]["context_overflow"] is True
    assert sample.calls[0]["faults"] == [Fault(0, "parts_read", "truncated", ()).record()]
    assert sample.scored is None
    held_as_a_record(sample)


def test_a_geometry_call_past_the_context_ends_the_geometry_call() -> None:
    sample = run(Model(answer(parts_text(*STOOL)), overflow()))
    assert len(sample.calls) == 2
    assert sample.calls[1]["klass"] == protocol.TRUNCATED
    held_as_a_record(sample)


def test_an_m1_pass_short_of_its_count_stays_scored_when_later_attempts_fail() -> None:
    """Stage 1b's choice: else the last attempt that passed M1 (brief §4: the list check decides no M1; review S3)."""
    model = Model(answer(parts_text(*STOOL)), answer(r1p(SEAT, LEG_A)), *[answer("not json")] * seeds.RETRIES)
    sample = run(model)
    assert len(sample.calls) == 1 + seeds.RETRIES + 1
    assert sample.calls[1]["m1_pass"] is True
    assert sample.calls[1]["passes"] is False
    assert sample.scored == 1
    held_as_a_record(sample)


@pytest.mark.parametrize("name", ["B0", "B1", "B2", "C2"])
def test_an_arm_not_in_b3_s_form_is_refused_before_any_call(name: str) -> None:
    """Hosted (C2), r0 (B0) or min/max boxes (B1, B2): refused by flags, nothing sent (review S5)."""
    model = Model()
    t = setting(model)
    with pytest.raises(ValueError, match=f"not {name}"):
        t2.run_sample(t2.Setting(**{**t.__dict__, "arm": ARMS[name]}), row={**META, "text": "a stool"}, seed=SEED)
    assert model.bodies == []


def test_an_arm_is_judged_by_its_flags_not_its_name() -> None:
    """B3's flags under another name run a passing sample (D3)."""
    model = Model(answer(parts_text(*STOOL)), answer(r1p(SEAT, LEG_A, LEG_B)))
    t = setting(model)
    sample = t2.run_sample(
        t2.Setting(**{**t.__dict__, "arm": dataclasses.replace(B3, name="X")}), row={**META, "text": "a"}, seed=SEED
    )
    assert sample.scored == 1


@pytest.mark.parametrize("change", [{"hosted": True}, {"form": R0}, {"h3": False}], ids=["hosted", "r0", "no_h3"])
def test_each_flag_alone_refuses_an_arm(change: dict[str, Any]) -> None:
    """B3 with one flag changed: each condition holds on its own, not only through H3 (no table arm has just one)."""
    arm = dataclasses.replace(B3, name="X", **change)
    model = Model()
    with pytest.raises(ValueError, match="not X"):
        t2.run_sample(t2.Setting(**{**setting(model).__dict__, "arm": arm}), row={**META, "text": "a stool"}, seed=SEED)
    assert model.bodies == []


def test_a_settings_mechanisms_are_what_its_calls_run_and_the_reader_accepts_them() -> None:
    """O181: T2 always (the list call runs first), T3 as rounds says, and the view only under T3."""
    on, off = setting(Model(), rounds=True, view=VIEW_1A), setting(Model(), view=VIEW_1A)
    assert t2.mechanisms(on) == {"t2": True, "t3": True, "view": VIEW_1A}
    assert t2.mechanisms(off) == {"t2": True, "t3": False, "view": None}
    assert t2.look(on).view == VIEW_1A
    for t in (on, off):
        records.check_mechanisms(t2.mechanisms(t), "x")  # the reader takes what the setting names


def test_a_setting_with_an_unknown_view_is_refused_before_any_call() -> None:
    """Rulings review T-SF, A-N2, E-N4: a bad view fails where the setting is made, not after two calls."""
    model = Model()
    with pytest.raises(ValueError, match="no view 'view-9'"):
        setting(model, rounds=True, view="view-9")
    assert model.bodies == []
