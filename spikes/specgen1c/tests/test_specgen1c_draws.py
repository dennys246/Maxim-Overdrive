"""Step 5's inputs (plan step 5; brief §7, §9): the R&D instrument, the panel and batch draws, and the pipelines.
Every refusal path of each reader is tested."""

from __future__ import annotations

import collections
import dataclasses
import hashlib
from pathlib import Path
from typing import Any

import pytest
import yaml
from _support1c import parts_text
from specgen1b import prompts
from specgen1b.strict import FileRefused
from specgen1c import alone, draws, instrument, pipelines, records, t2
from specgen1c.instrument import Instrument, read_instrument
from specgen1c.pipelines import read_pipelines
from test_specgen1c_t2 import LEG_A, LEG_B, SEAT, STOOL, Model, answer, r1p

POOL = prompts.tuning_pool()
INST = instrument.load_instrument()
BY_ID = {p["id"]: p for p in POOL}


def _yaml(tmp_path: Path, name: str, raw: Any) -> Path:
    path = tmp_path / name
    path.write_text(yaml.safe_dump(raw, sort_keys=False), encoding="utf-8")
    return path


def _raw(path: Path) -> dict[str, Any]:
    out: dict[str, Any] = yaml.safe_load(path.read_text(encoding="utf-8"))
    return out


# --- the instrument --------------------------------------------------------------------------------------------------


def test_the_shipped_instrument_is_the_briefs_and_names_the_owners_four() -> None:
    assert (INST.sample_seed, INST.batch_seed, INST.batch_prompts, INST.max_batches) == (0, 1000, 20, 10)
    assert (INST.panel_prompts, INST.panel_owner, INST.panel_seeds) == (10, ("m23", "f30", "b39", "g07"), (0, 1, 2))


def _edited(path: list[str], value: Any) -> dict[str, Any]:
    raw = _raw(instrument.INSTRUMENT)
    node = raw
    for k in path[:-1]:
        node = node[k]
    node[path[-1]] = value
    return raw


INSTRUMENT_REFUSALS = {
    "format": (_edited(["format"], "specgen1b-instrument"), "isn't 'specgen1c-instrument'"),
    "version": (_edited(["version"], 1), "version"),  # v1 numbered batches across steps (O187)
    "extra_key": ({**_raw(instrument.INSTRUMENT), "extra": 1}, "extra"),
    "seeds_not_a_mapping": (_edited(["seeds"], [0]), "seeds is a mapping"),
    "seed_not_whole": (_edited(["seeds", "batch"], 1.5), "whole numbers"),
    "seed_a_flag": (_edited(["seeds", "panel"], True), "whole numbers"),
    "sample_seed_too_big": (_edited(["seeds", "sample"], 100), "below 100"),
    "size_zero": (_edited(["sizes", "batch_prompts"], 0), "above 0"),
    "batches_over_passes": (_edited(["sizes", "max_batches"], 11), "at most 10"),
    "sample_seed_plus_passes": (_edited(["seeds", "sample"], 91), "the last pass's seed"),
    "owner_not_a_list": (_edited(["panel", "owner"], "m23"), "distinct prompt ids"),
    "owner_repeats": (_edited(["panel", "owner"], ["m23", "m23"]), "distinct prompt ids"),
    "owner_empty_id": (_edited(["panel", "owner"], [""]), "distinct prompt ids"),
    "seeds_empty": (_edited(["panel", "seeds"], []), "base seeds"),
    "seed_too_big": (_edited(["panel", "seeds"], [100]), "base seeds"),
    "seeds_repeat": (_edited(["panel", "seeds"], [1, 1]), "distinct"),
    "owner_over_size": (_edited(["panel", "prompts"], 2), "no more than the panel's"),
}


@pytest.mark.parametrize("case", list(INSTRUMENT_REFUSALS))
def test_the_instrument_reader_refuses_what_isnt_its_format(tmp_path: Path, case: str) -> None:
    raw, match = INSTRUMENT_REFUSALS[case]
    with pytest.raises(FileRefused, match=match):
        read_instrument(_yaml(tmp_path, "instrument.yaml", raw))


def test_the_instrument_accepts_a_sample_seed_whose_last_pass_seed_is_99(tmp_path: Path) -> None:
    """The boundary of the check above (O187 delta): sample 90 with ten batches puts the last pass at seed 99."""
    assert read_instrument(_yaml(tmp_path, "instrument.yaml", _edited(["seeds", "sample"], 90))).sample_seed == 90


def test_the_instruments_hash_is_its_files_bytes(tmp_path: Path) -> None:
    path = _yaml(tmp_path, "instrument.yaml", _raw(instrument.INSTRUMENT))
    assert read_instrument(path).sha256 == hashlib.sha256(path.read_bytes()).hexdigest()


# --- the panel -------------------------------------------------------------------------------------------------------


def test_the_panel_file_is_the_instruments_draw_and_holds_the_owners_four_and_every_possible_stratum() -> None:
    panel = draws.load_panel()
    assert len(panel) == INST.panel_prompts
    assert len(set(panel)) == len(panel)
    assert set(INST.panel_owner) <= set(panel)
    assert {BY_ID[p]["stratum"] for p in panel} == set(prompts.POSSIBLE)  # no impossible, every possible one
    assert list(panel) == [p["id"] for p in POOL if p["id"] in set(panel)]  # in the pool's order


PANEL = ["f16", "f29", "f30", "f44", "b35", "b39", "g07", "g19", "m23", "m41"]


def test_the_panel_is_pinned_with_two_glass_prompts() -> None:
    """O186: the owner's four cover every possible stratum, so the seed draws the other six; g19 stays, b34 leaves."""
    assert {BY_ID[o]["stratum"] for o in INST.panel_owner} == set(prompts.POSSIBLE)
    assert list(draws.load_panel()) == PANEL
    assert collections.Counter(BY_ID[p]["stratum"] for p in PANEL) == {
        "furniture": 4,
        "barriers": 2,
        "glass": 2,
        "mixed": 2,
    }


def test_the_panel_draws_one_prompt_for_each_stratum_the_owners_leave_empty() -> None:
    """With O185's three alone, glass is left empty. At seed 4001 and room for four, the seeded order alone would
    take m32 and no glass prompt; the fill puts g13 in first (O186 round 1, Exec SF: at seed 4000 g19 led the order
    anyway, so the old check passed with the fill deleted)."""
    three = draws.draw_panel(_inst(panel_owner=("m23", "f30", "b39"), panel_prompts=4, panel_seed=4001), POOL)
    assert three == ["f30", "b39", "g13", "m23"]


def _inst(**over: Any) -> Instrument:
    return dataclasses.replace(INST, **over)


def test_the_panel_draw_is_fixed_by_its_seed_and_moves_with_it() -> None:
    assert draws.draw_panel(INST, POOL) == draws.draw_panel(INST, POOL)
    assert draws.draw_panel(_inst(panel_seed=4001), POOL) != draws.draw_panel(INST, POOL)


def test_a_panel_owner_prompt_that_isnt_a_possible_dev_prompt_is_refused() -> None:
    impossible = next(p["id"] for p in POOL if p["stratum"] == "impossible")
    for owner in (("zz99",), (impossible,)):
        with pytest.raises(FileRefused, match="aren't possible-stratum dev prompts"):
            draws.draw_panel(_inst(panel_owner=owner), POOL)


@pytest.mark.parametrize("seed", range(4000, 4010))
def test_every_possible_stratum_is_in_the_panel_whatever_its_seed_draws(seed: int) -> None:
    """Round 1 Exec SF5: with one owner prompt and room for only four, the fill alone puts each stratum in."""
    small = _inst(panel_seed=seed, panel_owner=("m23",), panel_prompts=4)
    assert {BY_ID[p]["stratum"] for p in draws.draw_panel(small, POOL)} == set(prompts.POSSIBLE)


def test_a_pool_with_no_prompt_of_a_stratum_the_panel_needs_is_refused() -> None:
    no_glass = [p for p in POOL if p["stratum"] != "glass"]
    with pytest.raises(FileRefused, match="holds a glass prompt"):
        draws.draw_panel(_inst(panel_owner=("m23", "f30", "b39")), no_glass)


def test_a_panel_too_big_for_the_pool_is_refused() -> None:
    with pytest.raises(FileRefused, match="the panel needs"):
        draws.draw_panel(_inst(panel_prompts=500), POOL)


PANEL_REFUSALS: dict[str, tuple[dict[str, Any], str]] = {
    "format": ({"format": "specgen1b-panel"}, "isn't 'specgen1c-panel'"),
    "version": ({"version": 2}, "version"),
    "edited_prompts": ({"prompts": ["f01", *draws.load_panel()[1:]]}, "isn't the panel this instrument draws"),
    "edited_seeds": ({"seeds": [0, 1]}, "isn't the panel this instrument draws"),
    "extra_key": ({"instrument_sha256": "0" * 64}, "instrument_sha256"),
    "seeds_as_flags": ({"seeds": [False, True, 2]}, "isn't the panel this instrument draws"),  # round 1 TD-6
}


@pytest.mark.parametrize("case", list(PANEL_REFUSALS))
def test_the_panel_reader_refuses_an_edited_or_foreign_file(tmp_path: Path, case: str) -> None:
    over, match = PANEL_REFUSALS[case]
    path = _yaml(tmp_path, "panel.yaml", {**_raw(draws.PANEL), **over})
    with pytest.raises(FileRefused, match=match):
        draws.read_panel(path, INST, POOL)


# --- batches ---------------------------------------------------------------------------------------------------------


P1 = ["f11", "f14", "b16", "b17", "b24", "b29", "b34", "b36", "b38", "g09", "g14", "g21", "g23", "m21", "m25", "m28"]
P1 += ["m31", "m43", "m47", "m50"]


def _batches(step: str) -> list[draws.Batch]:
    panel = draws.load_panel()
    return [draws.batch(step, b, INST, POOL, panel) for b in range(1, INST.max_batches + 1)]


def test_step_ps_first_batch_is_pinned_and_holds_possible_prompts_less_the_panels() -> None:
    """Pinned so a change to the draw is loud (O187: step P is step 1, so its first pass shuffles at seed 1010)."""
    first = draws.batch("P", 1, INST, POOL, draws.load_panel())
    assert (first.ids, first.pass_, first.seed) == (P1, 0, 0)
    assert all(BY_ID[p]["stratum"] in prompts.POSSIBLE for p in first.ids)
    assert first.ids == [p["id"] for p in POOL if p["id"] in set(first.ids)]  # in the pool's order


@pytest.mark.parametrize("step", draws.R_AND_D)
def test_a_steps_batches_never_repeat_a_prompt_within_a_pass_or_a_sample_at_all(step: str) -> None:
    """O187: a pass is disjoint slices of one shuffle (117 prompts: five batches of 20), the next pass samples at the
    next seed, and so no two of a step's ten batches hold the same (prompt, seed): every key is new."""
    batches = _batches(step)
    assert [b.pass_ for b in batches] == [0] * 5 + [1] * 5
    assert [b.seed for b in batches] == [INST.sample_seed + b.pass_ for b in batches]
    for p in (0, 1):
        ids = [pid for b in batches if b.pass_ == p for pid in b.ids]
        assert len(ids) == len(set(ids)) == 5 * INST.batch_prompts
    pairs = [(pid, b.seed) for b in batches for pid in b.ids]
    assert len(pairs) == len(set(pairs)) == INST.max_batches * INST.batch_prompts


def test_each_step_and_pass_shuffles_on_its_own_seed_and_no_batch_holds_a_panel_prompt() -> None:
    panel = set(draws.load_panel())
    every = {step: _batches(step) for step in draws.R_AND_D}
    firsts = {tuple(every[step][0].ids) for step in draws.R_AND_D}
    assert len(firsts) == len(draws.R_AND_D)  # a step's seed is its own
    assert set(every["P"][5].ids) != set(every["P"][0].ids)  # the second pass reshuffles
    assert not any(panel & set(b.ids) for batches in every.values() for b in batches)


@pytest.mark.parametrize(
    ("step", "b", "match"),
    [("final", 1, "R&D step"), ("panel", 1, "R&D step"), ("P", 0, "1 to 10"), ("P", 11, "1 to 10")],
)
def test_a_batch_outside_an_r_and_d_step_or_its_ten_is_refused(step: str, b: int, match: str) -> None:
    with pytest.raises(ValueError, match=match):
        draws.batch(step, b, INST, POOL, draws.load_panel())


def test_a_pool_too_small_for_one_batch_is_refused() -> None:
    with pytest.raises(ValueError, match="fewer than one batch"):
        draws.batch("P", 1, dataclasses.replace(INST, batch_prompts=200), POOL, draws.load_panel())


# --- the pipelines ---------------------------------------------------------------------------------------------------


def test_the_shipped_pipelines_are_step_ps_two_arms_on_stage_1bs_loop_alone() -> None:
    entries = pipelines.load_pipelines()
    assert set(entries) == {"p4-b3", "p5-b3"}
    blocks = {}
    for name, e in entries.items():
        s = pipelines.setting(e, post=lambda p, d: (0, b""), clock=lambda: 0.0)
        assert isinstance(s, alone.Setting)
        assert s.pack.number == e.pack
        blocks[name] = pipelines.block(e, s)
        assert blocks[name]["mechanisms"] == alone.mechanisms()
        assert blocks[name]["decoding"]["thinking"] is False
    assert blocks["p4-b3"]["digest"] != blocks["p5-b3"]["digest"]  # the pack alone makes them two pipelines


def _entry(**over: Any) -> dict[str, Any]:
    base = {
        "what": "a test",
        "step": "P",
        "pack": 5,
        "arm": "B3",
        "model": "R",
        "engine": "engine-1",
        "thinking": False,
    }
    return {**base, "t2": False, "t3": False, "view": None, **over}


def _pipelines(tmp_path: Path, entries: Any, **top: Any) -> Path:
    raw = {"format": "specgen1c-pipelines", "version": 2, "pipelines": entries, **top}
    return _yaml(tmp_path, "pipelines.yaml", raw)


def test_a_t2_entry_makes_t2s_setting_and_its_mechanisms_follow_t3(tmp_path: Path) -> None:
    path = _pipelines(
        tmp_path,
        {"t2-only": _entry(t2=True), "t2-t3": _entry(t2=True, t3=True, view="view-1a")},
    )
    out = {}
    for name, e in read_pipelines(path).items():
        s = pipelines.setting(e, post=lambda p, d: (0, b""), clock=lambda: 0.0)
        assert isinstance(s, t2.Setting)
        assert s.rounds is e.t3
        out[name] = pipelines.mechanisms(s)
        records.check_mechanisms(out[name], name)
    assert out["t2-only"] == {"t2": True, "t3": False, "view": None}
    assert out["t2-t3"] == {"t2": True, "t3": True, "view": "view-1a"}


PIPELINE_REFUSALS = {
    "bad_name": ({"P4": _entry()}, "lower-case"),
    "not_a_mapping": ({"x": [1]}, "a mapping is required"),
    "missing_key": ({"x": {k: v for k, v in _entry().items() if k != "view"}}, "view"),
    "what_empty": ({"x": _entry(what=" ")}, "what is text"),
    "pack_unknown": ({"x": _entry(pack=3)}, "pack is one of"),
    "pack_a_flag": ({"x": _entry(pack=True)}, "pack is one of"),
    "arm_unknown": ({"x": _entry(arm="B9")}, "arm is one of"),
    "model_unknown": ({"x": _entry(model="Q")}, "arm is one of"),
    "arm_a_list": ({"x": _entry(arm=["B3"])}, "arm is one of"),  # round 1 TD-2: refused, not a TypeError
    "model_a_mapping": ({"x": _entry(model={"a": 1})}, "arm is one of"),
    "hosted_arm": ({"x": _entry(arm="C2")}, "local arms only"),  # round 1 AW-2
    "engine_not_text": ({"x": _entry(engine=1)}, "engine is an engine.yaml entry's name"),
    "engine_unknown": ({"x": _entry(engine="engine-9")}, "has no 'engine-9'"),
    "flag_not_bool": ({"x": _entry(thinking=1)}, "flags"),
    "t3_without_t2": ({"x": _entry(t3=True, view="view-1")}, "O182"),
    "t2_on_pack_4": ({"x": _entry(pack=4, t2=True)}, "beside pack 5"),
    "view_without_t3": ({"x": _entry(t2=True, view="view-1")}, "null without it"),
    "no_view_under_t3": ({"x": _entry(t2=True, t3=True)}, "null without it"),
    "unknown_view": ({"x": _entry(t2=True, t3=True, view="view-9")}, "null without it"),
    "no_entries": ({}, "at least one entry"),
}


@pytest.mark.parametrize("case", list(PIPELINE_REFUSALS))
def test_the_pipelines_reader_refuses_what_isnt_its_format(tmp_path: Path, case: str) -> None:
    entries, match = PIPELINE_REFUSALS[case]
    with pytest.raises(FileRefused, match=match):
        read_pipelines(_pipelines(tmp_path, entries))


@pytest.mark.parametrize(
    ("top", "match"),
    [({"format": "specgen1c-engine"}, "isn't 'specgen1c-pipelines'"), ({"version": 1}, "version")],
)
def test_the_pipelines_file_is_held_to_its_format_and_version(tmp_path: Path, top: Any, match: str) -> None:
    with pytest.raises(FileRefused, match=match):
        read_pipelines(_pipelines(tmp_path, {"x": _entry()}, **top))


def test_an_unknown_pipeline_name_is_refused() -> None:
    with pytest.raises(FileRefused, match="has no 'p9'"):
        pipelines.pipeline("p9")


def test_a_t2_pipeline_runs_t2s_sample_through_the_one_entry_point(tmp_path: Path) -> None:
    """``pipelines.run_sample`` takes T2's path for a T2 setting: the list call, then geometry on the list."""
    path = _pipelines(tmp_path, {"t2-only": _entry(t2=True)})
    model = Model(answer(parts_text(*STOOL)), answer(r1p(SEAT, LEG_A, LEG_B)))
    s = pipelines.setting(read_pipelines(path)["t2-only"], post=model, clock=lambda: 0.0)
    calls, scored = pipelines.run_sample(s, row={"text": "a small stool"}, seed=0)
    assert [c["role"] for c in calls] == ["list", "geometry"]
    assert scored == 1
    assert model.answers == []
