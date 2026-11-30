"""Stage 1b's loop, feedback and pack (brief §4, §6, §7), driven by a scripted fake model."""

from __future__ import annotations

import json
from pathlib import Path

import generate
import protocol
import pytest
import yaml
from _support import ARMS_YAML, INST, PACK_PATH, STOOL, FakeModel, box, part, r0, r1
from hypothesis import assume, given, settings
from hypothesis import strategies as st
from specgen1b import feedback, loop
from specgen1b.arms import ARMS, B_ARMS
from specgen1b.check import check_attempt
from specgen1b.faults import CONVERT, PLAN, READ, RULES, WORLD, Fault
from specgen1b.pack import example_form, read_pack
from specgen1b.strict import FileRefused

PACK = read_pack(PACK_PATH, INST)
OVERLAP = r1(
    [part("a", ["floor"]), part("b", [0])], box([0, 0, 0], [20, 20, 20], part=0), box([0, 0, 15], [20, 20, 40], part=1)
)
CLEAN = r1(
    [part("a", ["floor"]), part("b", [0])], box([0, 0, 0], [20, 20, 20], part=0), box([0, 0, 20], [20, 20, 40], part=1)
)
HEAVY = r1([part("block", ["floor"])], box([0, 0, 0], [100, 100, 100], "concrete", part=0))


def run(arm_name: str, replies: list[str | generate.Reply]) -> tuple[list[dict], FakeModel]:
    model = FakeModel(replies)
    attempts = loop.run_sample(
        model, pack=PACK, arm=ARMS[arm_name], prompt_text="a box", seed=3, inst=INST, arms_yaml=ARMS_YAML
    )
    return attempts, model


# --- the loop ---------------------------------------------------------------------------------------------------


def test_a_pass_ends_the_loop_and_h2_arms_continue_on_step_5_faults() -> None:
    attempts, _ = run("B1", [OVERLAP])
    assert [(a["m1_pass"], a["passes"]) for a in attempts] == [(True, True)]  # B1: no H2, the overlap doesn't count
    attempts, model = run("B2", [OVERLAP, CLEAN])
    assert [(a["m1_pass"], a["passes"]) for a in attempts] == [(True, False), (True, True)]
    assert loop.scored(attempts) == 1
    assert [b["seed"] for b in model.bodies] == [3, 103]


def test_the_loop_stops_after_the_third_retry_and_at_a_truncated_reply() -> None:
    attempts, model = run("B2", [HEAVY] * 4)
    assert [a["seed"] for a in attempts] == [3, 103, 203, 303]
    assert attempts[-1]["fed_back"] is None
    assert not model.replies
    attempts, _ = run("B2", [HEAVY, generate.Reply("", "length", 0, 1, 1)])
    assert [a["klass"] for a in attempts] == [protocol.REFUSED, protocol.TRUNCATED]


def test_a_context_overflow_is_a_truncated_reply_and_ends_the_loop() -> None:
    # X8: stage 1's server wrapper reports an overflow as an empty reply with no finish; it must end the loop.
    attempts, model = run("B2", [generate.Reply("", None, 0, None, None, context_overflow=True), CLEAN])
    assert [a["klass"] for a in attempts] == [protocol.TRUNCATED]
    assert len(model.replies) == 1


def test_a_parse_failure_is_fed_back_and_retried() -> None:
    attempts, model = run("B1", ["{not json", CLEAN])
    assert (
        attempts[0]["fed_back"]
        == "That reply was not one JSON object of the required form. Reply with a corrected object."
    )
    assert model.bodies[1]["messages"] == [
        *model.bodies[0]["messages"],
        {"role": "assistant", "content": "{not json"},
        {"role": "user", "content": attempts[0]["fed_back"]},
    ]


def test_the_scored_attempt_is_the_first_pass_else_the_last_m1_pass_else_the_last() -> None:
    attempts, _ = run("B2", [OVERLAP, HEAVY, HEAVY, HEAVY])  # feedback made a working spec worse: M1 is kept (W2)
    assert [a["m1_pass"] for a in attempts] == [True, False, False, False]
    assert loop.scored(attempts) == 0
    attempts, _ = run("B2", [HEAVY, OVERLAP, OVERLAP, HEAVY])
    assert loop.scored(attempts) == 2
    attempts, _ = run("B2", [HEAVY] * 4)
    assert loop.scored(attempts) == 3


def test_scored_reads_the_brief_s_rule_on_any_record() -> None:
    # The loop ends at a pass, so a pass is always its last attempt; a record re-read by the scorer is held to the
    # brief's rule as written all the same.
    def a(m1: bool, ok: bool) -> dict:
        return {"m1_pass": m1, "passes": ok}

    assert loop.scored([a(True, True), a(True, False)]) == 0
    assert loop.scored([a(True, False), a(True, False), a(False, False)]) == 1
    assert loop.scored([a(False, False), a(False, False)]) == 1


def test_step_5_faults_are_never_fed_back_outside_h2_arms() -> None:
    c = check_attempt(OVERLAP, "stop", arm=ARMS["B1"], grammar=True, inst=INST, arms_yaml=ARMS_YAML)
    assert c.rule_faults
    assert loop.fed(ARMS["B2"], c) == list(c.rule_faults)
    with pytest.raises(AssertionError):  # B1 passes on M1, so there is nothing for it to feed back
        loop.fed(ARMS["B1"], c)


@pytest.mark.parametrize(
    ("arm_name", "reply", "fed"),
    [
        ("B0", r0(box([0, 0, 0], [100, 100, 100], "concrete")), [(WORLD, "over_budget")]),  # step 4, every arm
        ("B1", r1([part("a", ["floor"]), part("a", [0])], *STOOL), [(PLAN, "plan_ref")]),  # plan faults: every r1 arm
        ("B2", OVERLAP, [(RULES, "parts_overlap")]),  # step 5: H2 arms only
        (
            "B3",
            OVERLAP.replace(
                '"min_cm": [0, 0, 15], "max_cm": [20, 20, 40]', '"at_cm": [0, 0, 15], "size_cm": [20, 20, 25]'
            ),
            [(RULES, "parts_overlap")],
        ),
        ("C2", OVERLAP, [(RULES, "parts_overlap")]),
    ],
)
def test_each_arm_feeds_back_what_the_brief_says(arm_name: str, reply: str, fed: list) -> None:
    attempts, _ = run(arm_name, [reply, CLEAN if ARMS[arm_name].form == "r1" else r0(box([0, 0, 0], [20, 20, 20]))])
    assert [(f["step"], f["code"]) for f in attempts[0]["faults"]] == fed
    assert attempts[0]["fed_back"] is not None


def test_world_outcomes_name_no_code_and_too_small_is_never_fed_back() -> None:
    outside = r1([part("block", ["floor"])], box([-60, 0, 0], [10, 10, 10], part=0))
    attempts, _ = run("B1", [outside, CLEAN])
    assert attempts[0]["fed_back"] == "The world could not place that object as it is. Reply with a corrected object."
    thin = r1(
        [part("plate", ["floor"]), part("lid", [0])],
        box([0, 0, 0], [100, 100, 1], part=0),
        box([0, 0, 0], [100, 100, 1], part=1),
    )
    attempts, _ = run("B2", [thin, CLEAN])
    assert attempts[0]["verdict"]["code"] == "too_small"
    assert "too_small" not in attempts[0]["fed_back"]
    assert attempts[0]["fed_back"].startswith("parts_overlap: primitive 0 (part 0) overlaps primitive 1 (part 1);")


_marked = st.from_regex(r"qz[a-z0-9]{3,6}", fullmatch=True)


@settings(max_examples=60, deadline=None)
@given(_marked, _marked, st.text(max_size=40))
def test_feedback_never_carries_text_the_model_wrote(a: str, b: str, tail: str) -> None:
    # Every kind of fault an r1 arm feeds back (a plan fault, an overlap, a floating part), with model-written names,
    # object name and intent, each marked "qz": no message may carry the marker.
    assume(a != b)
    intent = "qz" + tail
    replies = [
        r1([part(a, ["floor"]), part(a, [0])], *STOOL, intent=intent, name="qzobject"),
        r1(
            [part(a, ["floor"]), part(b, [0])],
            box([0, 0, 0], [20, 20, 20], part=0),
            box([0, 0, 15], [20, 20, 40], part=1),
            intent=intent,
        ),
        r1(
            [part(a, ["floor"]), part(b, ["floor"])],
            box([0, 0, 0], [20, 20, 20], part=0),
            box([40, 0, 25], [60, 20, 40], part=1),
            intent=intent,
        ),
        CLEAN,
    ]
    attempts, _ = run("B2", replies)
    messages = [x["fed_back"] for x in attempts if x["fed_back"]]
    assert [f["code"] for x in attempts[:3] for f in x["faults"]] == ["plan_ref", "parts_overlap", "plan_rest"]
    assert len(messages) == 3
    assert not [m for m in messages if "qz" in m]


@settings(max_examples=60, deadline=None)
@given(_marked, st.sampled_from(["primitive", "top", "material", "kind", "plan"]))
def test_step_4_and_plan_form_feedback_never_carries_model_text(marker: str, where: str) -> None:
    # BB3: step 4 feeds place's agent_text back; it holds only what simcore wrote, never a key or value the model did.
    d = json.loads(CLEAN)
    if where == "primitive":
        d["primitives"][0][marker] = 1
    elif where == "top":
        d[marker] = 1
    elif where == "material":
        d["primitives"][0]["material"] = marker
    elif where == "kind":
        d["primitives"][0]["kind"] = marker
    else:
        d["parts"][0][marker] = 1  # outside r1's form: only C2, unconstrained, can write it
    arm_name = "C2" if where == "plan" else "B2"
    model = FakeModel([json.dumps(d), CLEAN])
    attempts = loop.run_sample(
        model,
        pack=PACK,
        arm=ARMS[arm_name],
        prompt_text="x",
        seed=0,
        inst=INST,
        arms_yaml=ARMS_YAML,
        constrained=where != "plan",
    )
    assert attempts[0]["fed_back"] is not None
    assert marker not in attempts[0]["fed_back"]


# --- the feedback sentences ---------------------------------------------------------------------------------------


@pytest.mark.parametrize(("code", "cause"), sorted(feedback.SLOTS, key=str))
def test_each_sentence_names_exactly_its_indices(code: str, cause: str | None) -> None:
    s = feedback.load_sentences()
    names = sorted(feedback.SLOTS[(code, cause)])
    step = RULES if cause is None else (CONVERT if code in ("out_of_range", "bad_shape", "plan_form") else PLAN)
    values = {n: 1000 + 111 * k for k, n in enumerate(names)}  # distinct, and in no sentence's own words
    text = feedback.sentence(Fault(step, code, cause, tuple(values.items())), s)
    assert text.startswith(f"{code}: ")
    assert "{" not in text
    template = s.fixed[(code, cause)]
    for n, v in values.items():
        assert text.count(str(v)) == template.count("{" + n + "}") >= 1
    with pytest.raises(KeyError):  # an index its sentence doesn't name is a bug too
        feedback.sentence(Fault(step, code, cause, (*values.items(), ("spare", 1))), s)
    for missing in names:  # a fault that lacks an index its sentence names is a bug, raised
        with pytest.raises(KeyError):
            feedback.sentence(Fault(step, code, cause, tuple((n, v) for n, v in values.items() if n != missing)), s)


# Every spec-fault code place can raise on a spec, and the world outcomes (subcell_solids.md §11.3's class column).
PLACE_SPEC_FAULTS = {
    "out_of_range", "over_budget", "unknown_field", "missing_field", "bad_shape", "not_int", "not_finite",
    "unknown_material", "not_solid", "unknown_kind", "bad_name",
}  # fmt: skip


def test_every_code_place_can_raise_has_its_sentence_or_is_a_world_outcome() -> None:
    s = feedback.load_sentences()
    assert set(s.place_codes) == PLACE_SPEC_FAULTS
    assert s.world_outcome_codes == {"outside_extent", "space_taken", "name_taken"}
    assert s.never_fed == {"too_small"}
    for code in PLACE_SPEC_FAULTS:
        text = feedback.sentence(Fault(WORLD, code, None, (), code), s)
        assert text.startswith(f"{code}: ")
    assert feedback.sentence(Fault(WORLD, "over_budget", "primitives", (), "over_budget (primitives)"), s).startswith(
        "over_budget (primitives): "
    )
    for code in ("outside_extent", "space_taken"):
        assert code not in feedback.sentence(Fault(WORLD, code, None, (), code), s)
    with pytest.raises(ValueError, match="never fed back"):  # BB2: a too_small fault reaching here is a bug, raised
        feedback.sentence(Fault(WORLD, "too_small", None, (), "too_small"), s)
    assert feedback.sentence(Fault(READ, "parse_failure"), s) == s.parse_failure


def test_the_sentences_numbers_are_their_owners_values() -> None:
    # WB6: a frozen sentence must not tell the model a limit its owner no longer holds.
    from simcore.core.imagination import Budget  # noqa: PLC0415 - read once, for its numbers

    s = feedback.load_sentences()
    budget = Budget()
    assert f"{INST.reach_cm} cm" in s.fixed[("out_of_range", "reach")]
    assert f"0 to {INST.reach_cm} cm" in s.fixed[("out_of_range", "domain")]  # WD7
    over = s.place_codes["over_budget"]
    for number in (
        f"{budget.max_mass_kg:g} kg",
        f"{budget.max_extent_m * 100:g} cm",
        f"{budget.max_primitives} primitives",
    ):
        assert number in over, number


def _rewritten(tmp_path: Path, path: Path, edit: object) -> Path:
    doc = yaml.safe_load(path.read_text())
    edit(doc)  # type: ignore[operator]
    out = tmp_path / path.name
    out.write_text(yaml.safe_dump(doc, sort_keys=False))
    return out


@pytest.mark.parametrize(
    "edit",
    [
        lambda d: d.update(version=2),
        lambda d: d.update(extra=1),
        lambda d: d["spec_faults"]["plan_ref"].pop("self_rest"),
        lambda d: d["spec_faults"]["plan_ref"].update(self_rest="part {other} rests on itself."),
        lambda d: d["rule_faults"].update(parts_disconnected="primitive {primitive} floats."),
        lambda d: d.update(closing="Reply, part {part}."),
    ],
)
def test_the_sentences_file_is_refused_when_it_isnt_version_1s_shape(tmp_path: Path, edit: object) -> None:
    with pytest.raises(FileRefused):
        feedback.read_sentences(_rewritten(tmp_path, feedback.FEEDBACK, edit))


# --- the pack ---------------------------------------------------------------------------------------------------


def test_every_arm_says_parts_may_touch_and_never_that_they_may_overlap() -> None:
    for a in ARMS.values():
        text = PACK.instructions(a)
        assert "may touch, but never overlap" in text
        assert "touch or overlap" not in text


def test_the_arms_share_every_word_but_their_hypotheses_deltas() -> None:
    texts = {name: PACK.instructions(ARMS[name]) for name in B_ARMS}
    assert texts["B0"] != texts["B1"] != texts["B2"] != texts["B3"]
    assert PACK.instructions(ARMS["C2"]) == texts["B2"]
    base = PACK.slots
    for name, delta in (("B1", "H1"), ("B2", "H2"), ("B3", "H3")):
        for slot, text in PACK.deltas[delta].items():
            assert text.replace("$functions", ", ".join(INST.functions)) in texts[name]
            assert base[slot] not in texts[name] or base[slot] == ""
    h1 = PACK.deltas["H1"]["reply"].replace("$functions", ", ".join(INST.functions))
    assert texts["B0"].replace(base["reply"], h1) == texts["B1"]
    assert "$" not in texts["B1"]


def test_the_examples_are_stage_1s_four_objects_and_pass_every_check_in_each_form() -> None:
    stage1 = protocol.load_arms()["examples"]
    assert [ex["prompt"] for ex in PACK.examples] == [ex["prompt"] for ex in stage1]
    for ex, old in zip(PACK.examples, stage1, strict=True):
        assert ex["r0"] == old["reply"]
        for name in ("B0", "B2", "B3"):
            content = generate.compact(ex[example_form(ARMS[name])])
            c = check_attempt(content, "stop", arm=ARMS[name], grammar=True, inst=INST, arms_yaml=ARMS_YAML)
            assert (c.m1_pass, c.fault, c.rule_faults) == (True, None, ()), (ex["prompt"], name)


def test_an_arm_sees_its_own_example_form_and_schema() -> None:
    for name, form in (("B0", "r0"), ("B1", "r1"), ("B2", "r1"), ("B3", "r1_h3"), ("C2", "r1")):
        messages = PACK.messages(ARMS[name], "a lamp")
        assert messages[2]["content"] == generate.compact(PACK.examples[0][form])
        assert PACK.schema(ARMS[name]) == PACK.schemas[form]
        assert messages[-1] == {"role": "user", "content": "Design: a lamp"}
        if form != "r0":
            assert list(json.loads(messages[2]["content"])) == ["format", "intent", "name", "parts", "primitives"]


@pytest.mark.parametrize(
    "edit",
    [
        lambda d: d.update(version=2),
        lambda d: d.update(pack=2),  # pack 2 must live in pack_02.yaml
        lambda d: d["instructions"]["deltas"]["H2"].update(reply="x"),  # H1 already overrides `reply`
        lambda d: d["instructions"]["deltas"]["H3"].update(colour="x"),  # no such slot
        lambda d: d["instructions"]["slots"].pop("checks"),
        lambda d: d["examples"].pop(),
        lambda d: d["examples"][0].update(prompt="a wooden bench"),
        lambda d: d["schemas"]["r1"]["properties"]["parts"]["items"]["properties"]["function"]["enum"].pop(),
        lambda d: d["schemas"]["r0"].update(maxProperties=3),
        lambda d: d["schemas"]["r1"].update(required=["intent", "format", "name", "parts", "primitives"]),
        lambda d: d["examples"][1].update(
            r1={k: d["examples"][1]["r1"][k] for k in ("intent", "format", "name", "parts", "primitives")}
        ),
    ],
)
def test_a_pack_outside_its_contract_is_refused(tmp_path: Path, edit: object) -> None:
    with pytest.raises(FileRefused):
        read_pack(_rewritten(tmp_path, PACK_PATH, edit), INST)


@pytest.mark.parametrize(
    "edit",
    [
        lambda d: d["instructions"].update(
            common=d["instructions"]["common"].replace("may touch, but never overlap", "may touch or overlap")
        ),
        # XD7: the positive sentence kept, the forbidden one added, so only _OVERLAP_ALLOWED can refuse it
        lambda d: d["instructions"].update(common=d["instructions"]["common"] + "\nThin parts may overlap.\n"),
        # A2: H1's delta must name the instrument's list, not a copy of it
        lambda d: d["instructions"]["deltas"]["H1"].update(
            reply=d["instructions"]["deltas"]["H1"]["reply"].replace("$functions", "chair, leg")
        ),
        lambda d: d["examples"][0]["r1"]["primitives"][0].update(max_cm=[40, 40, 35]),  # not r0's object any more
        lambda d: d["examples"][2]["r1_h3"]["primitives"][1].update(radius_cm=31),
        lambda d: d["instructions"]["deltas"]["H2"].update(checks="$colour"),  # a slot the reader doesn't fill
    ],
)
def test_the_reader_holds_every_pack_to_the_briefs_section_6(tmp_path: Path, edit: object) -> None:
    # A2: a later pack, which no test reads, is held by its reader: may touch, never overlap; the same four objects.
    path = _rewritten(tmp_path, PACK_PATH, edit)
    with pytest.raises(FileRefused):
        read_pack(path, INST)
