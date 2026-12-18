"""Step 5's runner (plan step 5): a pipeline on a draw, written as a ``specgen1c-run`` file one sample at a time,
resumable, every refusal before the first call. No test calls a model or reads git: the connection is a fake and
stage 1b's provenance (its frozen checks and the engine tree, which run git) is fixed."""

from __future__ import annotations

import dataclasses
import json
from pathlib import Path
from typing import Any

import pytest
from specgen1b import prompts
from specgen1b import provenance as provenance_1b
from specgen1c import closed, draws, host, instrument, pipelines, records, runset
from specgen1c.calls import CallFailed
from test_specgen1c_alone import GOOD
from test_specgen1c_t2 import answer

from simcore.core.digest import digest

WEIGHTS = "ab" * 32
PROPS: dict[str, Any] = {
    "build_info": "b10621-c1d0e7a00",
    "model_path": "/models/Qwen3.5-27B-Q8_0.gguf",
    "default_generation_settings": {"n_ctx": 16384},
    "total_slots": 1,
}
STAGE1B_PROVENANCE = {"frozen": {"stage1": "x", "stage1b": "y"}, "spike_tree": {"stage1": "a", "stage1b": "b"}}


class Server:
    """A fake connection: ``props`` as given, and every POST answered with a passing object until ``fail_after``
    POSTs, when it fails as the real connection does (``CallFailed``)."""

    def __init__(self, props: dict[str, Any], fail_after: int | None = None) -> None:
        self.answers_props, self.fail_after, self.posts = props, fail_after, 0

    def props(self) -> object:
        return self.answers_props

    def post(self, path: str, data: bytes) -> tuple[int, bytes]:
        if self.fail_after is not None and self.posts >= self.fail_after:
            raise CallFailed("ConnectionResetError: the fake server went away")
        self.posts += 1
        return answer(GOOD)


@pytest.fixture
def server(monkeypatch: pytest.MonkeyPatch) -> Server:
    fake = Server(dict(PROPS))
    monkeypatch.setattr(host, "Connection", lambda endpoint, timeout_s: fake)
    monkeypatch.setattr(provenance_1b, "provenance", lambda: json.loads(json.dumps(STAGE1B_PROVENANCE)))
    return fake


def _main(tmp_path: Path, *args: str) -> tuple[int, list[str]]:
    said: list[str] = []
    ticks = iter(range(100_000))
    argv = ["--pipeline", "p5-b3", "--endpoint", "http://127.0.0.1", "--weights-sha256", WEIGHTS]
    code = runset.main([*argv, "--out", str(tmp_path), *args], clock=lambda: float(next(ticks)), write=said.append)
    return code, said


def _read(path: Path) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    return records.read_run(path)


def test_a_batch_run_samples_its_draw_at_its_passs_seed_under_the_pipelines_digest(
    tmp_path: Path, server: Server
) -> None:
    """Batch 6 is the second pass's first (O187): its samples run at the sample seed plus one, so its keys are new."""
    code, said = _main(tmp_path, "--step", "P", "--batch", "6")
    assert code == 0
    head, samples = _read(tmp_path / "P-b06-p5-b3.jsonl")
    inst = instrument.load_instrument()
    batch = draws.batch("P", 6, inst, prompts.tuning_pool(), draws.load_panel()).ids
    assert [s["key"]["prompt_id"] for s in samples] == batch
    assert {s["key"]["seed"] for s in samples} == {inst.sample_seed + 1}
    e = pipelines.pipeline("p5-b3")
    assert head["pipeline"] == pipelines.block(e, pipelines.setting(e, post=server.post, clock=lambda: 0.0))
    assert head["step"] == "P"
    assert server.posts == len(batch)
    prov = head["provenance"]
    assert prov["draw"] == {"batch": 6, "pass": 1, "prompts": batch}
    assert prov["model"] == {"id": "R", "file": "Qwen3.5-27B-Q8_0.gguf", "weights_sha256": WEIGHTS}
    assert prov["server"] == "b10621-c1d0e7a00"
    assert prov["instrument_sha256"] == inst.sha256
    files = prov["files"]
    assert {
        f"spikes/specgen1c/{n}" for n in ("formats.yaml", "pipelines.yaml", "panel.yaml", "packs/pack_05.yaml")
    } <= set(files)
    ours, theirs = files["spikes/specgen1c/instrument.yaml"], files["spikes/specgen1b/instrument.yaml"]
    assert ours == inst.sha256  # round 1 AW-1: both instruments, neither overwriting the other
    assert theirs != ours
    assert prov["spike_tree"]["stage1c"]
    assert prov["frozen"] == STAGE1B_PROVENANCE["frozen"]
    assert said == [f"runset: P-b06-p5-b3.jsonl: {json.dumps(runset.summary(samples))}"]


def test_a_panel_run_samples_each_panel_prompt_at_each_panel_seed_as_step_panel(tmp_path: Path, server: Server) -> None:
    assert _main(tmp_path, "--panel", "--step", "P")[0] == 0
    head, samples = _read(tmp_path / "panel-p5-b3.jsonl")
    assert head["provenance"]["draw"]["for_step"] == "P"  # the panel page's stage order (round 1 AW-5)
    inst = instrument.load_instrument()
    expected = [(p, s) for p in draws.load_panel() for s in inst.panel_seeds]
    assert [(s["key"]["prompt_id"], s["key"]["seed"]) for s in samples] == expected
    assert head["step"] == "panel"
    assert {s["key"]["step"] for s in samples} == {"panel"}


def test_a_pipelines_panel_set_is_made_once_and_a_later_step_cannot_remake_or_extend_it(
    tmp_path: Path, server: Server
) -> None:
    """O187, N4: a pipeline's panel samples are one set, its ``for_step`` the first step that showed it. A panel run
    of the same pipeline for another step is refused, with or without ``--resume``, and the file is left as it was."""
    assert _main(tmp_path, "--panel", "--step", "P")[0] == 0
    path = tmp_path / "panel-p5-b3.jsonl"
    before = path.read_bytes()
    assert _main(tmp_path, "--panel", "--step", "T1")[0] == 2
    assert _main(tmp_path, "--panel", "--step", "T1", "--resume")[0] == 2
    assert path.read_bytes() == before
    assert _main(tmp_path, "--panel", "--step", "P", "--resume")[0] == 0  # its own step resumes: nothing left to make
    assert path.read_bytes() == before


def test_a_closed_steps_batch_is_refused_before_any_call_and_its_panel_still_runs(
    tmp_path: Path, server: Server, capsys: pytest.CaptureFixture[str]
) -> None:
    # O189 (1): once a step's labels close, no batch of it runs after the panel was seen.
    seal = closed.Seal("sha256:" + "0" * 64, "sha256:" + "0" * 64)
    closed.write_closed(closed.close(closed.Closed({}), "P", ["sha256/c14n-1:" + "a" * 64], {"P-b01": seal}))
    assert _main(tmp_path, "--step", "P", "--batch", "2")[0] == 2
    assert "step P's labels closed" in capsys.readouterr().err
    assert (server.posts, list(tmp_path.glob("*.jsonl"))) == (0, [])
    assert _main(tmp_path, "--panel", "--step", "P")[0] == 0  # the panel is what a closed step is for


def test_a_pipeline_shows_on_the_panel_at_its_own_step_and_runs_no_earlier_batch(
    tmp_path: Path, server: Server, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # O189 (3): the owner's ruling on review 5p's Trust B1: the pipeline, not the operator, names the step.
    assert _main(tmp_path, "--panel", "--step", "T1")[0] == 2
    assert "p5-b3 enters at step P: its panel run shows there, not at T1" in capsys.readouterr().err
    t1 = dataclasses.replace(pipelines.pipeline("p5-b3"), name="t1-arm", step="T1")
    monkeypatch.setattr(pipelines, "pipeline", lambda name: t1)
    assert _main(tmp_path, "--step", "P", "--batch", "1")[0] == 2
    assert "t1-arm enters at step T1: it runs no batch of the earlier step P" in capsys.readouterr().err
    assert (server.posts, list(tmp_path.glob("*.jsonl"))) == (0, [])


def test_a_run_that_stops_keeps_its_samples_and_resume_makes_only_the_rest(tmp_path: Path, server: Server) -> None:
    server.fail_after = 7
    code, _ = _main(tmp_path, "--step", "P", "--batch", "5")
    assert code == 3
    path = tmp_path / "P-b05-p5-b3.jsonl"
    assert len(_read(path)[1]) == 7
    server.fail_after = None
    assert _main(tmp_path, "--step", "P", "--batch", "5")[0] == 2  # never overwritten without --resume
    code, said = _main(tmp_path, "--step", "P", "--batch", "5", "--resume")
    assert code == 0
    samples = _read(path)[1]
    assert json.loads(said[0].split(": ", 2)[2])["samples"] == len(samples)  # the whole run's, not 13 (Exec SF3)
    assert len(samples) == instrument.load_instrument().batch_prompts
    assert server.posts == len(samples)


def test_resume_refuses_another_runs_file(tmp_path: Path, server: Server) -> None:
    assert _main(tmp_path, "--step", "P", "--batch", "5")[0] == 0
    path = tmp_path / "P-b05-p5-b3.jsonl"
    head, samples = _read(path)
    head["provenance"]["model"]["weights_sha256"] = "cd" * 32
    path.write_text("".join(json.dumps(r) + "\n" for r in [head, *samples]), encoding="utf-8")
    assert _main(tmp_path, "--step", "P", "--batch", "5", "--resume")[0] == 2


@pytest.mark.parametrize(
    "args",
    [
        ["--panel"],
        ["--panel", "--step", "P", "--batch", "5"],
        ["--panel", "--step", "final"],
        ["--step", "P"],
        ["--batch", "5"],
        ["--step", "final", "--batch", "5"],
        ["--step", "P", "--batch", "11"],
        ["--step", "P", "--batch", "5", "--timeout-s", "nan"],
        ["--step", "P", "--batch", "5", "--timeout-s", "0"],
        ["--step", "P", "--batch", "5", "--weights-sha256", "oops"],
    ],
    ids=[
        "panel_no_step",
        "panel_and_batch",
        "panel_not_r_and_d",
        "no_batch",
        "no_step",
        "not_r_and_d",
        "before_k5",
        "nan",
        "zero",
        "weights_not_a_sha256",
    ],
)
def test_a_draw_or_timeout_the_runner_cant_run_is_refused_before_any_call(
    tmp_path: Path, server: Server, args: list[str]
) -> None:
    assert _main(tmp_path, *args)[0] == 2
    assert server.posts == 0
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize(
    "props",
    [{**PROPS, "build_info": "b1-0"}, {**PROPS, "model_path": "/m/Qwen3.5-4B-Q8_0.gguf"}, {**PROPS, "total_slots": 2}],
    ids=["build", "model", "slots"],
)
def test_a_server_that_isnt_the_pipelines_engine_and_model_is_refused(
    tmp_path: Path, server: Server, props: dict[str, Any]
) -> None:
    server.answers_props = props
    assert _main(tmp_path, "--step", "P", "--batch", "5")[0] == 2
    assert server.posts == 0


def test_a_mistyped_endpoint_and_an_unknown_pipeline_are_refused(tmp_path: Path, server: Server) -> None:
    said: list[str] = []
    base = ["--weights-sha256", WEIGHTS, "--out", str(tmp_path), "--step", "P", "--batch", "5"]
    for bad in ("localhost:8080", "http://[host", "http://a b:80", "http://127.0.0.1\n"):  # TD-3, TD-8
        assert runset.main(["--pipeline", "p5-b3", "--endpoint", bad, *base], write=said.append) == 2
    assert runset.main(["--pipeline", "p9", "--endpoint", "http://127.0.0.1", *base], write=said.append) == 2
    assert server.posts == 0
    assert said == []


def test_an_output_directory_that_cant_be_made_is_a_local_file_refusal(tmp_path: Path, server: Server) -> None:
    blocker = tmp_path / "file"
    blocker.write_text("not a directory", encoding="utf-8")
    assert _main(blocker / "runs", "--step", "P", "--batch", "5")[0] == 2


def _sample(calls: list[dict[str, Any]]) -> dict[str, Any]:
    return {"key": {}, "calls": calls}


def _c(role: str, *codes: tuple[int, str], tokens: int | None = 10, wall: float | None = 1.0) -> dict[str, Any]:
    faults = [{"step": step, "code": code} for step, code in codes]
    return {"role": role, "faults": faults, "prompt_tokens": tokens, "completion_tokens": tokens, "wall_s": wall}


def test_the_summary_counts_calls_by_role_and_list_refusals_by_code() -> None:
    """O164: a step's list refusals by code; a list fault is step 0 wherever it is recorded (plan §3 (8))."""
    samples = [
        _sample([_c("list", (0, "parts_read")), _c("list", (0, "parts_budget")), _c("geometry", (5, "overlap"))]),
        _sample([_c("list"), _c("geometry", (6, "parts_count")), _c("round", (0, "parts_ref"), tokens=None, wall=0)]),
    ]
    assert runset.summary(samples) == {
        "samples": 2,
        "calls": {"geometry": 2, "list": 3, "round": 1},
        "prompt_tokens": 50,
        "completion_tokens": 50,
        "wall_s": 5.0,
        "list_refusals": {"parts_budget": 1, "parts_read": 1, "parts_ref": 1},
    }


@pytest.mark.parametrize("edit", ["another_prompt", "an_edited_prompt_block"])
def test_resume_refuses_a_file_holding_a_sample_outside_its_draw(tmp_path: Path, server: Server, edit: str) -> None:
    """Round 1 TD-1: a sample of another prompt, appended by hand, is refused, not kept as the run's; delta 1 N5: so is
    one of the draw's keys whose prompt block isn't its row's."""
    server.fail_after = 3
    assert _main(tmp_path, "--step", "P", "--batch", "5")[0] == 3
    server.fail_after = None
    path = tmp_path / "P-b05-p5-b3.jsonl"
    head, samples = _read(path)
    stray = json.loads(json.dumps(samples[0]))
    if edit == "another_prompt":
        stray["key"]["prompt_id"] = "m23"  # a panel prompt, never in a batch
        samples.append(stray)
    else:
        samples[0]["prompt"]["stratum"] = "glass" if samples[0]["prompt"]["stratum"] != "glass" else "mixed"
    path.write_text("".join(json.dumps(r) + "\n" for r in [head, *samples]), encoding="utf-8")
    assert _main(tmp_path, "--step", "P", "--batch", "5", "--resume")[0] == 2


def test_resume_drops_a_last_line_cut_off_mid_write_and_finishes_the_run(
    tmp_path: Path, server: Server, capsys: pytest.CaptureFixture[str]
) -> None:
    """Round 1 TD-7, Exec SF1: a line cut off by a kill was never a sample; every complete line stays."""
    server.fail_after = 5
    assert _main(tmp_path, "--step", "P", "--batch", "5")[0] == 3
    path = tmp_path / "P-b05-p5-b3.jsonl"
    whole = path.read_bytes()
    path.write_bytes(whole + whole.splitlines(keepends=True)[-1][:40])  # half of a sixth line
    server.fail_after = None
    assert _main(tmp_path, "--step", "P", "--batch", "5", "--resume")[0] == 0
    assert "dropped a last line cut off mid-write (40 bytes)" in capsys.readouterr().err
    assert len(_read(path)[1]) == instrument.load_instrument().batch_prompts
    assert path.read_bytes().startswith(whole)


@pytest.mark.parametrize(
    ("cut", "says"),
    [(b'{"kind": "hea', "header was cut off mid-write"), (b'{"kind": "header"\n', "header isn't JSON")],
    ids=["cut_off", "not_json"],
)
def test_a_header_cut_off_mid_write_leaves_nothing_to_resume_and_the_file_untouched(
    tmp_path: Path, server: Server, cut: bytes, says: str, capsys: pytest.CaptureFixture[str]
) -> None:
    """Delta 1 N2: refused, never emptied, and the operator told why; the file is theirs to remove."""
    path = tmp_path / "P-b05-p5-b3.jsonl"
    path.write_bytes(cut)
    assert _main(tmp_path, "--step", "P", "--batch", "5", "--resume")[0] == 2
    assert says in capsys.readouterr().err
    assert path.read_bytes() == cut


def test_a_torn_tail_on_another_runs_file_is_refused_before_anything_is_cut(tmp_path: Path, server: Server) -> None:
    """Delta 1 N1: the header is checked before the tail is touched, so another run's file stays byte for byte."""
    server.fail_after = 3
    assert _main(tmp_path, "--step", "P", "--batch", "5")[0] == 3
    path = tmp_path / "P-b05-p5-b3.jsonl"
    head, samples = _read(path)
    head["provenance"]["model"]["weights_sha256"] = "cd" * 32
    torn = "".join(json.dumps(r) + "\n" for r in [head, *samples]).encode() + b'{"kind": "sam'
    path.write_bytes(torn)
    server.fail_after = None
    assert _main(tmp_path, "--step", "P", "--batch", "5", "--resume")[0] == 2
    assert path.read_bytes() == torn


def test_a_sample_the_reader_would_refuse_is_never_written(
    tmp_path: Path, server: Server, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Round 1 Exec SF2: checked before it is appended, so the batch stops at once and the file stays resumable."""
    list_call = {"role": "list", "round": None, "attempt": 0, "seed": 10000, "messages_digest": "x"}
    monkeypatch.setattr(pipelines, "run_sample", lambda s, row, seed: ((list_call,), None))  # refused by check_sample
    assert _main(tmp_path, "--step", "P", "--batch", "5")[0] == 2
    assert _read(tmp_path / "P-b05-p5-b3.jsonl")[1] == []


def test_a_sample_whose_calls_arent_its_pipelines_mechanisms_is_never_written(
    tmp_path: Path, server: Server, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Delta 1 N3: a well-formed sample of a list that never passed, which ``check_sample`` accepts, is refused by the
    mechanisms check alone: step P's pipeline has no T2, so it makes no list call."""
    list_call = {
        "role": "list", "round": None, "attempt": 0, "seed": 10000, "messages_digest": digest(["list", 0]),
        "raw": "{}", "reasoning": None, "finish": "stop", "context_overflow": False, "reasoning_chars": 0,
        "prompt_tokens": 1, "completion_tokens": 1, "wall_s": 0.0,
    }  # fmt: skip
    monkeypatch.setattr(pipelines, "run_sample", lambda s, row, seed: ((list_call,), None))
    assert _main(tmp_path, "--step", "P", "--batch", "5")[0] == 2
    assert _read(tmp_path / "P-b05-p5-b3.jsonl")[1] == []
