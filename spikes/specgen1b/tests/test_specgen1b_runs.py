"""Stage 1b's runs, records, freeze, prompt sources and C2's refusal (brief §6, §7; plan §3, §4, §7; checklist W16)."""

from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
from typing import Any

import generate
import protocol
import pytest
import specgen1b
import yaml
from _support import ARMS_YAML, CLEAN, HEAVY, INST, OVERLAP, PACK_PATH, PROMPTS, PROV, FakeModel, head, pack
from specgen1b import HERE, freeze, prompts, records, run, runcell, serve
from specgen1b import arms as arms_module
from specgen1b.arms import A3_PACK, ARMS
from specgen1b.strict import FileRefused


def b_sampler(model: FakeModel, arm: str = "B2") -> runcell.Sampler:
    return runcell.b_arm_sampler(model, pack(), ARMS[arm], INST, ARMS_YAML)


# --- records ------------------------------------------------------------------------------------------------------


def test_a_run_file_holds_a_versioned_header_and_one_keyed_sample_per_prompt(tmp_path: Path) -> None:
    out = tmp_path / "run.jsonl"
    written = runcell.run_cell(
        head(), out, PROMPTS, b_sampler(FakeModel([OVERLAP, CLEAN, HEAVY, HEAVY, HEAVY, HEAVY])), inst=INST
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
    runcell.run_cell(head(), out, PROMPTS[:1], b_sampler(FakeModel([CLEAN])), inst=INST)
    with out.open("a") as f:
        f.write('{"kind": "sam')  # a stop mid-write
    assert runcell.run_cell(head(), out, PROMPTS, b_sampler(FakeModel([CLEAN])), inst=INST) == 1
    assert len(records.read_run(out)[1]) == 2
    with pytest.raises(FileRefused, match="another run"):
        runcell.run_cell(head(arm="B1"), out, PROMPTS, b_sampler(FakeModel([]), "B1"), inst=INST)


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
        # TB3: wrongly typed fields are refused with the file and line, never a crash later in the scorer
        (0, lambda r: r.update(pack=[]), "pack and model"),
        (0, lambda r: r["run"].update(iteration=None), "iteration"),
        (0, lambda r: r["run"].update(iteration=True), "iteration"),
        (0, lambda r: r.update(schema_digest=7), "schema digest"),
        (1, lambda r: r["attempts"].append(3), "attempt 1"),
        (1, lambda r: r["attempts"][0].pop("raw"), "holding"),
        (1, lambda r: r["attempts"][0].update(raw=7), "raw is text"),
        (1, lambda r: r["attempts"][0].update(prompt_tokens="9"), "token counts"),
        (1, lambda r: r["attempts"][0].update(wall_s="fast"), "wall_s"),
        (1, lambda r: r.update(scored=True), "scored"),
        (1, lambda r: r.update(scored=0.5), "scored"),  # XD5, RC4
        (1, lambda r: r["key"].update(seed={}), "whole-number seed"),
        (1, lambda r: r["prompt"].update(seen="yes"), "stratum, family and seen"),
    ],
)
def test_the_run_reader_refuses_what_isnt_its_format(tmp_path: Path, line: int, edit: Any, match: str) -> None:
    out = tmp_path / "run.jsonl"
    runcell.run_cell(head(), out, PROMPTS, b_sampler(FakeModel([CLEAN, CLEAN])), inst=INST)
    rows = [json.loads(x) for x in out.read_text().splitlines()]
    edit(rows[line])
    out.write_text("".join(json.dumps(r) + "\n" for r in rows))
    with pytest.raises(FileRefused, match=match):
        records.read_run(out)


R0_GOOD = json.dumps({"intent": "x", "name": "crate", "primitives": [
    {"kind": "box", "min_cm": [0, 0, 0], "max_cm": [40, 40, 50], "material": "wood"}]})  # fmt: skip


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
    runcell.run_cell(head("A3"), out, PROMPTS[:1], runcell.a3_sampler(server, ARMS_YAML, INST), inst=INST)  # type: ignore[arg-type]
    _, samples = records.read_run(out)
    assert samples[0]["key"]["pack"] == A3_PACK
    attempts = samples[0]["attempts"]
    assert attempts[0]["fed_back"] == "The world refused that object: over_budget. Reply with a corrected object."
    assert server.model.bodies[0] == generate.request_body(ARMS_YAML, "A3", server.model.bodies[0]["messages"], 0)
    assert samples[0]["scored"] == 1


def test_the_a3_reruns_header_records_stage_1s_retries_not_the_loops() -> None:
    # XD5, WB10: the A3 rerun retries as arms.yaml's A3 does; equal today, so the test makes them differ.
    a3_yaml = {**ARMS_YAML, "arms": {**ARMS_YAML["arms"], "A3": {**ARMS_YAML["arms"]["A3"], "retries": 2}}}
    assert INST.retries != 2
    h = runcell.header({}, run={}, pack=None, arm="A3", model={}, runtime="r", machine="m", prompt_source={},
                       schema=None, inst=INST, arms_yaml=a3_yaml)  # fmt: skip
    assert h["decoding"]["retries"] == 2
    assert runcell.header({}, run={}, pack=pack(), arm="B2", model={}, runtime="r", machine="m", prompt_source={},
                          schema=None, inst=INST, arms_yaml=a3_yaml)["decoding"]["retries"] == INST.retries  # fmt: skip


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
    assert set(hashes) - {freeze.PROMPTS_TEST} == set(freeze.FROZEN)  # plan §7's instrument, by name (A1)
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


def test_the_host_side_and_the_tools_may_change_after_the_freeze(tmp_path: Path) -> None:
    # C2's hosted client is built after the freeze (plan §9), and a page fix must not void earlier runs (A1).
    base = _copy(tmp_path)
    freeze.write(base, "a" * 64)
    before = freeze.check(base)
    for name in freeze.UNFROZEN:
        (base / name).write_text((base / name).read_text() + "\n# changed after the freeze\n")
    assert freeze.check(base) == before
    assert set(freeze.FROZEN) | set(freeze.UNFROZEN) == {p.name for p in [*HERE.glob("*.py"), *HERE.glob("*.yaml")]}


@pytest.mark.parametrize(
    ("edit", "match"),
    [
        (lambda lines: [*lines, lines[-1]], "second prompts_test"),  # TB8
        (lambda lines: [*lines, next(x for x in lines if x.endswith("solids.py"))], "listed twice"),
        (lambda lines: [*lines, "abc  extra.py"], "not '<sha256>  <name>'"),
    ],
)
def test_a_manifest_with_a_line_twice_or_malformed_is_refused(tmp_path: Path, edit: Any, match: str) -> None:
    base = _copy(tmp_path)
    path = freeze.write(base, "a" * 64)
    path.write_text("\n".join(edit(path.read_text().splitlines())) + "\n")
    with pytest.raises(freeze.FreezeRefused, match=match):
        freeze.check(base)


def test_a_manifest_that_is_not_utf8_is_refused(tmp_path: Path) -> None:
    base = _copy(tmp_path)
    freeze.write(base, "a" * 64).write_bytes(b"\xff\xfe not text\n")  # TF4
    with pytest.raises(freeze.FreezeRefused, match="readable UTF-8"):
        freeze.check(base)


def test_a_file_the_manifest_does_not_list_is_refused(tmp_path: Path) -> None:
    base = _copy(tmp_path)
    freeze.write(base, "a" * 64)
    (base / "extra.py").write_text("x = 1\n")
    with pytest.raises(freeze.FreezeRefused, match="neither FROZEN nor UNFROZEN"):
        freeze.check(base)
    (base / "extra.py").unlink()
    (base / "solids.py").unlink()
    with pytest.raises(freeze.FreezeRefused, match="missing"):
        freeze.check(base)
    with pytest.raises(freeze.FreezeRefused, match="64"):
        freeze.write(_copy(tmp_path / "again"), "not a hash")


SEALED_SHA256 = "1588ab05a84edb5c6d2f5d01c0ee541529d7ee764268529e44b3e56cc5225913"  # the owner's, at the freeze


def test_this_tree_is_the_frozen_one_and_a_run_on_other_weights_refuses_before_any_request(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # The freeze (owner, 2026-11-30; plan §8): every frozen file matches freeze.sha256, which pins the sealed file.
    assert freeze.check(HERE)[freeze.PROMPTS_TEST] == SEALED_SHA256
    argv = ["b-arms", "--endpoint", "never-contacted", "--model", "S", "--weights-sha256", "x",
            "--out-dir", str(tmp_path / "o"), "--pack", str(PACK_PATH), "--iteration", "1"]  # fmt: skip
    assert run.main(argv) == 2  # refused at the weights, before any request reaches the endpoint
    assert "measured weights" in capsys.readouterr().err
    assert not (tmp_path / "o").exists()


@pytest.mark.parametrize("k", [1, 3])  # XN4: an iteration other than 1 reaches choose_prompts
def test_a_run_writes_one_file_per_arm_over_the_prompts_its_kind_samples(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, k: int
) -> None:
    # X9: run._run past provenance, its tree and server stood in; the header names the run, and runcell chose the
    # prompts (iteration 1's slice; the whole dev pool for the A3 rerun).
    monkeypatch.setattr(run, "provenance", lambda: PROV)
    monkeypatch.setattr(generate, "check_weights", lambda w, m: w)
    monkeypatch.setattr(serve, "local", lambda *a: (FakeModel([CLEAN] * 40), "b10621"))
    monkeypatch.setattr(generate, "Server", lambda e: FakeServer([R0_GOOD] * 150))
    common = ["--endpoint", "e", "--model", "S", "--weights-sha256", "w", "--out-dir", str(tmp_path)]
    assert run.main(["b-arms", *common, "--pack", str(PACK_PATH), "--iteration", str(k), "--arms", "B1", "B2"]) == 0
    slice_k = prompts.slice_ids(k, INST)
    for arm in ("B1", "B2"):
        h, samples = records.read_run(tmp_path / f"p01-tuning-k{k:02d}-S-{arm}.jsonl")
        assert (h["run"], h["arm"], h["prompts"]["ids"]) == ({"what": "b-arms", "split": "tuning", "iteration": k},
                                                             arm, slice_k)  # fmt: skip
        assert [s["key"]["prompt_id"] for s in samples] == slice_k
        assert {s["key"]["seed"] for s in samples} == {INST.seeds["sample"]}
    assert run.main(["a3-rerun", *common]) == 0
    h, samples = records.read_run(tmp_path / "a3-dev-S-A3.jsonl")
    assert h["run"] == {"what": "a3-rerun", "split": "dev", "iteration": None}
    assert len(samples) == len(prompts.tuning_pool()) == len(h["prompts"]["ids"])


def test_c2_needs_its_provider_model_cap_pack_and_prompts(capsys: pytest.CaptureFixture[str]) -> None:
    # O109 names all three; the run itself is test_specgen1b_hosted's.
    with pytest.raises(SystemExit):
        run.parse_args(["c2", "--provider", "anthropic", "--hosted-model", "m", "--spend-cap-usd", "5"])
    with pytest.raises(SystemExit):
        run.parse_args(["c2", "--provider", "p", "--hosted-model", "m", "--spend-cap-usd", "5", "--pack", "p",
                        "--out-dir", "o", "--test", "t"])  # fmt: skip
    capsys.readouterr()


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


def _test_file(tmp_path: Path, rows: list[dict[str, Any]], version: int = 0, **over: Any) -> tuple[Path, str]:
    """A stand-in sealed file in the sealed file's own format: version 0, a split name, the prompts."""
    path = tmp_path / "prompts_test.yaml"
    path.write_text(yaml.safe_dump({"version": version, "split": "test", "prompts": rows, **over}, sort_keys=False))
    return path, hashlib.sha256(path.read_bytes()).hexdigest()


GOOD = {"id": "t001", "stratum": "furniture", "text": "a made-up bench", "expect": ["wood"], "family": "bench",
        "seen": True}  # fmt: skip


def test_the_test_prompts_are_read_only_at_the_frozen_hash(tmp_path: Path) -> None:
    path, digest = _test_file(tmp_path, [GOOD, {**GOOD, "id": "t002", "text": "a made-up lectern", "hard": "shape"}])
    assert [p["id"] for p in prompts.read_test_prompts(path, digest)] == ["t001", "t002"]
    with pytest.raises(FileRefused, match="SHA-256"):
        prompts.read_test_prompts(path, "0" * 64)
    for wrong in (tmp_path / "typo.yaml", tmp_path):  # TF1: a missing path or a directory, refused at the final test
        with pytest.raises(FileRefused, match="can't be read"):
            prompts.read_test_prompts(wrong, digest)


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
        [{**GOOD, "id": ["t001"]}],  # TB7
        [{**GOOD, "expect": "wood"}],
        [{**GOOD, "family": ""}],  # D5-1: as the refusal says, non-empty
        [{**GOOD, "family": "  "}],
        [{**GOOD, "template": 3}],  # D5-1: a template is text
        [{**GOOD, "id": "f01"}],  # WB5: stage 1's dev prompt f01 has this id
    ],
)
def test_a_test_file_outside_its_format_is_refused(tmp_path: Path, rows: list[Any]) -> None:
    path, digest = _test_file(tmp_path, rows)
    with pytest.raises(FileRefused):
        prompts.read_test_prompts(path, digest)


@pytest.mark.parametrize(
    ("version", "over", "match"),
    [
        (1, {}, "version"),  # the sealed file is version 0 (owner, 2026-11-30)
        (2, {}, "version"),
        (0, {"split": ""}, "split"),
        (0, {"split": 3}, "split"),
        (0, {"extra": 1}, "unknown keys"),
    ],
)
def test_a_test_file_outside_the_sealed_files_format_is_refused(
    tmp_path: Path, version: int, over: dict[str, Any], match: str
) -> None:
    path, digest = _test_file(tmp_path, [GOOD], version, **over)
    with pytest.raises(FileRefused, match=match):
        prompts.read_test_prompts(path, digest)


def test_a_test_file_without_its_split_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "prompts_test.yaml"
    path.write_text(yaml.safe_dump({"version": 0, "prompts": [GOOD]}, sort_keys=False))
    with pytest.raises(FileRefused, match="missing keys"):
        prompts.read_test_prompts(path, hashlib.sha256(path.read_bytes()).hexdigest())


def test_protocol_reads_the_dev_pool_it_always_did() -> None:
    assert len(prompts.tuning_pool()) == 150
    assert protocol.load_prompts("dev") == prompts.tuning_pool()


def test_a_stage_1_name_resolving_elsewhere_refuses_the_import(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    # A7: an installed module named like one of stage 1's is never used in its place.
    specgen1b.check_stage1()
    elsewhere = importlib.util.spec_from_file_location("protocol", tmp_path / "protocol.py")
    monkeypatch.setattr(importlib.util, "find_spec", lambda name: elsewhere)
    with pytest.raises(ImportError, match="not stage 1's"):
        specgen1b.check_stage1(("protocol",))
    monkeypatch.setattr(importlib.util, "find_spec", lambda name: None)
    with pytest.raises(ImportError, match="resolves to None"):
        specgen1b.check_stage1(("score",))


@pytest.mark.parametrize(
    ("data", "match"),
    [
        (b'{"a": ' + b"9" * 5000 + b"}\n", "not strict JSON"),  # past Python's digit limit
        (b"[" * 200_000 + b"]" * 200_000 + b"\n", "not strict JSON"),  # nesting too deep
        (b'{"a": "\xff"}\n', "not a readable UTF-8 file"),
        (b'{"a": 1, "a": 2}\n', "twice"),  # the wire's strict JSON: no repeated keys
        (b'{"a": NaN}\n', "not strict JSON"),
        (b'{"a": -Infinity}\n', "not strict JSON"),
        (b'{"a": 1e999}\n', "overflows"),  # N1: a real past a float's range
        (b'{"a": 9007199254740992}\n', "past 2"),  # N1: 2**53, past the wire's integer range
        (b'{"a": -9007199254740992}\n', "past 2"),  # D4-1: the bound is on the magnitude
        (b'{"wall_s": ' + b"9" * 401 + b"}\n", "past 2"),  # N1: once an OverflowError in _check_attempt
        (b"[1]\n", "not a JSON object"),
    ],
)
def test_every_stage_1b_jsonl_reader_refuses_a_malformed_file(tmp_path: Path, data: bytes, match: str) -> None:
    # TE2: run files, keys, labels and items share read_jsonl; each of these was a traceback, now a refusal.
    path = tmp_path / "bad.jsonl"
    path.write_bytes(data)
    with pytest.raises(FileRefused, match=match):
        records.read_run(path)
    with pytest.raises(FileRefused, match="readable"):
        records.read_run(tmp_path)  # a directory
