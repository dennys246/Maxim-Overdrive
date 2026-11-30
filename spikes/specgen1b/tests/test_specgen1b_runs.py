"""Stage 1b's runs, records, freeze, prompt sources and C2's refusal (brief §6, §7; plan §3, §4, §7; checklist W16)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import generate
import protocol
import pytest
import yaml
from _support import ARMS_YAML, CLEAN, HEAVY, INST, OVERLAP, FakeModel, pack
from specgen1b import HERE, freeze, prompts, records, run, serve
from specgen1b import arms as arms_module
from specgen1b.arms import A3_PACK, ARMS
from specgen1b.strict import FileRefused

PROV: dict[str, Any] = {  # what provenance() reads from a frozen tree, stood in for here
    "frozen": {"stage1": {"arms.yaml": "a"}, "stage1b": {"check.py": "b", "prompts_test": "c"}},
    "simcore_commit": "0" * 40,
    "src_tree": "1" * 40,
    "spike_tree": {"stage1": "2", "stage1b": "3"},
    "lockfile": {"name": "py3.12.txt", "sha256": "4"},
    "data_sha256": {"materials/core.yaml": "5", "world/actions.yaml": "6"},
}
MODEL = {"id": "S", "repo": "r", "revision": "v", "file": "f", "weights_sha256": "w", "weights_measured": True}
PROMPTS = [
    {"id": "f01", "stratum": "furniture", "text": "a box"},
    {"id": "f02", "stratum": "furniture", "text": "a crate"},
]


def head(arm: str = "B2", **over: Any) -> dict[str, Any]:
    p = pack()
    h = run.header(
        PROV,
        run={"what": "b-arms", "split": "tuning", "iteration": 1},
        pack=None if arm == "A3" else p,
        arm=arm,
        model=MODEL,
        runtime="b10621-c1d0e7a00",
        machine="test",
        prompt_source={"source": "slice", "sha256": "x", "ids": ["f01", "f02"]},
        schema=ARMS_YAML["schema"] if arm == "A3" else p.schema(ARMS[arm]),
        inst=INST,
        arms_yaml=ARMS_YAML,
    )
    if arm == "A3":
        h["run"] = {"what": "a3-rerun", "split": "dev", "iteration": None}
    h.update(over)
    return h


def b_sampler(model: FakeModel, arm: str = "B2") -> run.Sampler:
    return run.b_arm_sampler(model, pack(), ARMS[arm], INST, ARMS_YAML)


# --- records ------------------------------------------------------------------------------------------------------


def test_a_run_file_holds_a_versioned_header_and_one_keyed_sample_per_prompt(tmp_path: Path) -> None:
    out = tmp_path / "run.jsonl"
    written = run.run_cell(
        head(), out, PROMPTS, b_sampler(FakeModel([OVERLAP, CLEAN, HEAVY, HEAVY, HEAVY, HEAVY])), seed=0
    )
    assert written == 2
    h, samples = records.read_run(out)
    assert (h["format"], h["version"], h["pack"]["key"]) == ("specgen1b-run", 1, pack().sha256)
    assert h["subcell_solids"]["commit"] == INST.subcell_solids["commit"]  # delta 1, D4: the preview's revision
    assert [s["key"] for s in samples] == [
        {"pack": pack().sha256, "model": "S", "arm": "B2", "prompt_id": "f01", "seed": 0},
        {"pack": pack().sha256, "model": "S", "arm": "B2", "prompt_id": "f02", "seed": 0},
    ]
    assert [(len(s["attempts"]), s["scored"]) for s in samples] == [(2, 1), (4, 3)]


def test_a_stopped_run_resumes_and_a_file_of_another_run_is_refused(tmp_path: Path) -> None:
    out = tmp_path / "run.jsonl"
    run.run_cell(head(), out, PROMPTS[:1], b_sampler(FakeModel([CLEAN])), seed=0)
    with out.open("a") as f:
        f.write('{"kind": "sam')  # a stop mid-write
    assert run.run_cell(head(), out, PROMPTS, b_sampler(FakeModel([CLEAN])), seed=0) == 1
    assert len(records.read_run(out)[1]) == 2
    with pytest.raises(FileRefused, match="another run"):
        run.run_cell(head(arm="B1"), out, PROMPTS, b_sampler(FakeModel([]), "B1"), seed=0)


@pytest.mark.parametrize(
    ("line", "edit", "match"),
    [
        (0, lambda r: r.update(version=2), "version"),
        (0, lambda r: r.update(format="specgen1b-runs"), "header"),
        (0, lambda r: r.pop("subcell_solids"), "missing"),
        (
            0,
            lambda r: r["run"].update(split="test", what="b-arms", iteration=None) or r["run"].update(split="dev"),
            "split",
        ),
        (1, lambda r: r.update(version=0), "version 1 sample"),
        (1, lambda r: r["key"].pop("pack"), "missing"),
        (1, lambda r: r["key"].update(arm="B1"), "another run"),
        (1, lambda r: r.update(scored=5), "scored"),
        (2, lambda r: r["key"].update(prompt_id="f01"), "twice"),
    ],
)
def test_the_run_reader_refuses_what_isnt_its_format(tmp_path: Path, line: int, edit: Any, match: str) -> None:
    out = tmp_path / "run.jsonl"
    run.run_cell(head(), out, PROMPTS, b_sampler(FakeModel([CLEAN, CLEAN])), seed=0)
    rows = [json.loads(x) for x in out.read_text().splitlines()]
    edit(rows[line])
    out.write_text("".join(json.dumps(r) + "\n" for r in rows))
    with pytest.raises(FileRefused, match=match):
        records.read_run(out)


class FakeServer:
    """Stands for stage 1's generate.Server in the A3 rerun: stage 1's own run_sample talks to it."""

    def __init__(self, replies: list[str]) -> None:
        self.model = FakeModel(replies)

    def chat(self, body: dict[str, Any]) -> generate.Reply:
        return self.model(body)[0]


def test_the_a3_rerun_is_stage_1s_protocol_exactly_and_keyed_stage1_a3(tmp_path: Path) -> None:
    heavy_r0 = json.dumps({"intent": "x", "name": "block", "primitives": [
        {"kind": "box", "min_cm": [0, 0, 0], "max_cm": [100, 100, 100], "material": "concrete"}]})  # fmt: skip
    good_r0 = json.dumps({"intent": "x", "name": "crate", "primitives": [
        {"kind": "box", "min_cm": [0, 0, 0], "max_cm": [40, 40, 50], "material": "wood"}]})  # fmt: skip
    server = FakeServer([heavy_r0, good_r0])
    out = tmp_path / "a3.jsonl"
    run.run_cell(head("A3"), out, PROMPTS[:1], run.a3_sampler(server, ARMS_YAML, 0), seed=0)  # type: ignore[arg-type]
    _, samples = records.read_run(out)
    assert samples[0]["key"]["pack"] == A3_PACK
    attempts = samples[0]["attempts"]
    assert attempts[0]["fed_back"] == "The world refused that object: over_budget. Reply with a corrected object."
    assert server.model.bodies[0] == generate.request_body(ARMS_YAML, "A3", server.model.bodies[0]["messages"], 0)
    assert samples[0]["scored"] == 1


# --- the freeze, and nothing running before it ------------------------------------------------------------------


def _copy(tmp_path: Path) -> Path:
    base = tmp_path / "specgen1b"
    base.mkdir(parents=True)
    for p in [*HERE.glob("*.py"), *HERE.glob("*.yaml")]:
        (base / p.name).write_bytes(p.read_bytes())
    return base


def test_the_freeze_manifest_holds_every_root_file_and_the_test_prompts_hash(tmp_path: Path) -> None:
    base = _copy(tmp_path)
    with pytest.raises(freeze.FreezeRefused, match="isn't frozen yet"):
        freeze.check(base)
    freeze.write(base, "a" * 64)
    hashes = freeze.check(base)
    assert hashes[freeze.PROMPTS_TEST] == "a" * 64
    assert set(hashes) - {freeze.PROMPTS_TEST} == {p.name for p in [*HERE.glob("*.py"), *HERE.glob("*.yaml")]}
    with pytest.raises(freeze.FreezeRefused, match="frozen once"):
        freeze.write(base, "b" * 64)
    (base / "feedback.yaml").write_text((base / "feedback.yaml").read_text() + "\n# tuned\n")
    with pytest.raises(freeze.FreezeRefused, match=r"differ.*feedback\.yaml"):
        freeze.check(base)


def test_a_manifest_without_the_test_prompts_hash_is_refused(tmp_path: Path) -> None:
    base = _copy(tmp_path)
    freeze.write(base, "a" * 64)
    path = base / freeze.MANIFEST
    path.write_text("".join(x + "\n" for x in path.read_text().splitlines() if not x.endswith(freeze.PROMPTS_TEST)))
    with pytest.raises(freeze.FreezeRefused, match="prompts' hash"):
        freeze.check(base)


def test_a_file_the_manifest_does_not_list_is_refused(tmp_path: Path) -> None:
    base = _copy(tmp_path)
    freeze.write(base, "a" * 64)
    (base / "extra.py").write_text("x = 1\n")
    with pytest.raises(freeze.FreezeRefused, match="unlisted"):
        freeze.check(base)
    with pytest.raises(freeze.FreezeRefused, match="64"):
        freeze.write(_copy(tmp_path / "again"), "not a hash")


def test_this_tree_is_not_frozen_so_every_run_refuses_before_any_request(capsys: pytest.CaptureFixture[str]) -> None:
    assert not (HERE / freeze.MANIFEST).exists()  # the freeze is the owner's call (plan §8)
    argv = ["b-arms", "--endpoint", "never-contacted", "--model", "S", "--weights-sha256", "x", "--out-dir", "o",
            "--pack", "p", "--iteration", "1"]  # fmt: skip
    assert run.main(argv) == 2
    assert "isn't frozen yet" in capsys.readouterr().err


def test_c2_refuses_until_the_owner_names_its_provider_model_and_cap(capsys: pytest.CaptureFixture[str]) -> None:
    assert run.main(["c2"]) == 2
    assert "provider, model, spend cap" in capsys.readouterr().err
    assert run.main(["c2", "--provider", "p", "--hosted-model", "m", "--spend-cap-usd", "5"]) == 2
    assert "isn't built" in capsys.readouterr().err
    with pytest.raises(serve.HostedNotBuilt):
        serve.hosted("p", "m", None)


def test_the_entry_points_take_only_stage_1bs_arms() -> None:
    assert run.parse_args(["b-arms", "--endpoint", "e", "--model", "S", "--weights-sha256", "w", "--out-dir", "o",
                           "--pack", "p", "--iteration", "2"]).arms == ["B0", "B1", "B2", "B3"]  # fmt: skip
    for bad in (["--arms", "A3"], ["--arms", "C2"], ["--arms", "B4"]):
        with pytest.raises(SystemExit):
            run.parse_args(["b-arms", "--endpoint", "e", "--model", "S", "--weights-sha256", "w", "--out-dir", "o",
                            "--pack", "p", "--iteration", "2", *bad])  # fmt: skip
    with pytest.raises(KeyError):
        arms_module.arm("A0")


# --- prompt sources -------------------------------------------------------------------------------------------------


def test_the_slice_is_20_possible_dev_prompts_drawn_from_1000_plus_k() -> None:
    k1, k2 = prompts.slice_ids(1, INST), prompts.slice_ids(2, INST)
    assert len(k1) == len(set(k1)) == 20
    assert k1 != k2
    assert k1 == prompts.slice_ids(1, INST)
    strata = {p["id"]: p["stratum"] for p in prompts.tuning_pool()}
    assert {strata[i] for i in k1 + k2} <= set(prompts.POSSIBLE)
    for bad in (0, 11):
        with pytest.raises(ValueError, match="count from 1"):
            prompts.slice_ids(bad, INST)


def _test_file(tmp_path: Path, rows: list[dict[str, Any]], version: int = 1) -> tuple[Path, str]:
    path = tmp_path / "prompts_test.yaml"
    path.write_text(yaml.safe_dump({"version": version, "prompts": rows}, sort_keys=False))
    return path, hashlib.sha256(path.read_bytes()).hexdigest()


GOOD = {"id": "t001", "stratum": "furniture", "text": "a made-up bench", "expect": ["wood"], "family": "bench",
        "seen": True}  # fmt: skip


def test_the_test_prompts_are_read_only_at_the_frozen_hash(tmp_path: Path) -> None:
    path, digest = _test_file(tmp_path, [GOOD, {**GOOD, "id": "t002", "text": "a made-up lectern", "hard": "shape"}])
    assert [p["id"] for p in prompts.read_test_prompts(path, digest)] == ["t001", "t002"]
    with pytest.raises(FileRefused, match="SHA-256"):
        prompts.read_test_prompts(path, "0" * 64)


@pytest.mark.parametrize(
    "rows",
    [
        [{**GOOD, "stratum": "impossible"}],
        [{k: v for k, v in GOOD.items() if k != "family"}],
        [{k: v for k, v in GOOD.items() if k != "seen"}],
        [{**GOOD, "seen": "yes"}],
        [{**GOOD, "colour": "red"}],
        [{**GOOD, "hard": "physics"}],
        [{**GOOD, "text": " "}],
        [GOOD, {**GOOD, "text": "another"}],  # a repeated id
        [GOOD, {**GOOD, "id": "t002"}],  # a repeated text
        [],
        ["a bench"],
    ],
)
def test_a_test_file_outside_its_format_is_refused(tmp_path: Path, rows: list[Any]) -> None:
    path, digest = _test_file(tmp_path, rows)
    with pytest.raises(FileRefused):
        prompts.read_test_prompts(path, digest)


def test_a_test_file_of_another_version_is_refused(tmp_path: Path) -> None:
    path, digest = _test_file(tmp_path, [GOOD], version=2)
    with pytest.raises(FileRefused, match="version"):
        prompts.read_test_prompts(path, digest)


def test_protocol_reads_the_dev_pool_it_always_did() -> None:
    assert len(prompts.tuning_pool()) == 150
    assert protocol.load_prompts("dev") == prompts.tuning_pool()
