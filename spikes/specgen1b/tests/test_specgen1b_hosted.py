"""C2's hosted client (brief §6; O109): the request it sends, the reply it reads, its spend cap and its run, against a
stand-in for the API. No test calls a model (plan §7)."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import anthropic
import generate
import httpx2
import pytest
from _support import ARMS_YAML, CLEAN, INST, PROV, TEST_IDS, FakeModel, pack_for
from specgen1b import loop, prompts, records, run, serve
from specgen1b.arms import ARMS
from specgen1b.check import check_attempt
from specgen1b.strict import FileRefused

C2 = INST.final_test["c2_model"]
PACK_04 = Path(run.__file__).parent / "packs" / "pack_04.yaml"
PACK_01 = Path(run.__file__).parent / "packs" / "pack_01.yaml"


@dataclass
class Usage:
    input_tokens: int = 3000
    output_tokens: int = 2000
    cache_creation_input_tokens: int | None = None
    cache_read_input_tokens: int | None = None


@dataclass
class Block:
    type: str
    text: str = ""


@dataclass
class Message:
    text: str = CLEAN
    model: str = C2
    stop_reason: str = "end_turn"
    usage: Usage = field(default_factory=Usage)

    @property
    def content(self) -> list[Block]:
        return [Block("thinking"), Block("text", self.text)]


class FakeAPI:
    """The SDK client's ``messages.create``: the next scripted message, every request kept."""

    def __init__(self, replies: list[Message]) -> None:
        self.replies, self.requests = list(replies), list[dict[str, Any]]()
        self.messages = self

    def create(self, **request: Any) -> Message:
        self.requests.append(request)
        return self.replies.pop(0)


def _body(constrained: bool = True) -> dict[str, Any]:
    """The first body the loop sends C2, as ``loop.run_sample`` builds it."""
    model = FakeModel([CLEAN])
    loop.run_sample(model, pack=pack_for("test"), arm=ARMS["C2"], prompt_text="a chair", seed=0, inst=INST,
                    arms_yaml=ARMS_YAML, constrained=constrained)  # fmt: skip
    return model.bodies[0]


def _keys(value: object) -> set[str]:
    if isinstance(value, dict):
        return set(value) | {k for v in value.values() for k in _keys(v)}
    if isinstance(value, list):
        return {k for v in value for k in _keys(v)}
    return set()


# --- the request ------------------------------------------------------------------------------------------------


def test_the_request_keeps_the_turns_and_drops_only_the_sampling_the_model_takes_none_of() -> None:
    body = _body()
    req = serve.hosted_request(body, model=C2)
    assert req["system"] == body["messages"][0]["content"]
    assert req["messages"] == body["messages"][1:]  # the examples and the prompt, unchanged
    assert set(req) == {"model", "max_tokens", "system", "messages", "output_config"}
    assert (req["model"], req["max_tokens"], req["output_config"]["effort"]) == (C2, 16_000, "high")
    schema = req["output_config"]["format"]["schema"]
    assert req["output_config"]["format"]["type"] == "json_schema"
    assert not _keys(schema) & {"minimum", "maximum", "maxItems", "pattern"}  # the API takes none of them
    assert {"enum", "anyOf"} <= _keys(schema)  # what it takes stays a constraint
    unconstrained = serve.hosted_request(_body(constrained=False), model=C2)
    assert "format" not in unconstrained["output_config"]


@pytest.mark.parametrize(
    "change",
    [
        lambda b: b.update(logit_bias={}),  # a key C2 would drop unseen
        lambda b: b["messages"].pop(0),  # no system turn first
        lambda b: b["messages"].append({"role": "tool", "content": "x"}),
        lambda b: b.update(messages=b["messages"][:1]),  # a system turn and nothing to answer
    ],
)
def test_a_body_c2_cant_translate_whole_is_refused(change: Any) -> None:
    body = _body()
    change(body)
    with pytest.raises(ValueError, match="C2"):
        serve.hosted_request(body, model=C2)


# --- the reply --------------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("stop", "finish"),
    [("end_turn", "stop"), ("stop_sequence", "stop"), ("max_tokens", "length"), ("refusal", "refusal")],
)
def test_a_reply_is_its_text_its_finish_in_the_loops_words_and_every_token(stop: str, finish: str) -> None:
    usage = Usage(input_tokens=10, output_tokens=7, cache_creation_input_tokens=3, cache_read_input_tokens=2)
    reply = serve.hosted_reply(Message("{}", stop_reason=stop, usage=usage), model=C2)
    assert reply == generate.Reply("{}", finish, 0, 15, 7)


def test_a_reply_from_another_model_or_for_a_stop_a_run_never_asks_for_is_refused() -> None:
    with pytest.raises(serve.HostedReplyRefused, match="answered"):
        serve.hosted_reply(Message(model="claude-opus-5-5"), model=C2)
    for stop in ("tool_use", "pause_turn", None):
        with pytest.raises(serve.HostedReplyRefused, match="stopped"):
            serve.hosted_reply(Message(stop_reason=stop), model=C2)  # type: ignore[arg-type]


def test_a_truncated_or_refused_reply_reads_as_the_loop_reads_any() -> None:
    # The loop's own step 1: max_tokens is truncated, before any parse; a refusal's text is fed back if unreadable.
    for stop, klass in (("max_tokens", "truncated"), ("refusal", "parse_failure")):
        reply = serve.hosted_reply(Message("", stop_reason=stop), model=C2)
        checked = check_attempt(
            reply.content, reply.finish, arm=ARMS["C2"], grammar=True, inst=INST, arms_yaml=ARMS_YAML
        )
        assert checked.klass == klass


# --- the spend cap ----------------------------------------------------------------------------------------------


def test_the_ledger_counts_every_call_across_a_restart_and_the_cap_stops_the_next(tmp_path: Path) -> None:
    ledger = tmp_path / "c2.spend.jsonl"
    meter = serve.Spend.open(ledger, 1.0, C2)
    meter.charge(Usage(input_tokens=100_000, output_tokens=10_000))  # $0.80 + $0.40
    assert meter.spent_usd == pytest.approx(1.2)
    again = serve.Spend.open(ledger, 1.0, C2)
    assert again.spent_usd == pytest.approx(1.2)
    with pytest.raises(serve.SpendCapReached, match="isn't made"):
        again.reserve({"max_tokens": 1})
    ledger.write_text(ledger.read_text() + '{"input_tok')  # a torn last line, left by a stop mid-write
    assert serve.Spend.open(ledger, 5.0, C2).spent_usd == pytest.approx(1.2)


def test_the_reservation_is_the_calls_worst_case(tmp_path: Path) -> None:
    meter = serve.Spend.open(tmp_path / "l.jsonl", 0.65, C2)
    meter.reserve({"max_tokens": 16_000})  # $0.64 of output and a few characters of request: under 0.65
    with pytest.raises(serve.SpendCapReached):
        serve.Spend.open(tmp_path / "m.jsonl", 0.64, C2).reserve({"max_tokens": 16_000})


@pytest.mark.parametrize(("cap", "model"), [(0.0, C2), (-1.0, C2), (float("inf"), C2), (float("nan"), C2), (5.0, "m")])
def test_a_cap_that_isnt_a_positive_number_or_a_model_without_a_price_is_refused(
    tmp_path: Path, cap: float, model: str
) -> None:
    with pytest.raises(serve.HostedNotBuilt):
        serve.Spend.open(tmp_path / "l.jsonl", cap, model)


def test_a_call_is_charged_before_its_reply_is_read_so_a_refused_reply_still_counts(tmp_path: Path) -> None:
    meter = serve.Spend.open(tmp_path / "l.jsonl", 10.0, C2)
    chat, runtime = serve.hosted("anthropic", C2, meter, FakeAPI([Message(model="other")]))
    assert runtime.startswith("anthropic-python ")
    with pytest.raises(serve.HostedReplyRefused):
        chat(_body())
    assert meter.spent_usd == pytest.approx(0.104)  # 3,000 in and 2,000 out at $8 and $40 a million
    with pytest.raises(serve.HostedNotBuilt, match="client"):
        serve.hosted("openai", C2, meter, FakeAPI([]))


# --- the run ----------------------------------------------------------------------------------------------------


def _c2(tmp_path: Path, *extra: str, cap: str = "5") -> list[str]:
    return ["c2", "--provider", "anthropic", "--hosted-model", C2, "--spend-cap-usd", cap, "--pack", str(PACK_04),
            "--out-dir", str(tmp_path), *extra]  # fmt: skip


def test_a_probe_writes_a_file_no_scorer_reads_and_runs_once(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    api = FakeAPI([Message(), Message()])
    monkeypatch.setattr(run, "provenance", lambda: PROV)
    monkeypatch.setattr(serve.anthropic, "Anthropic", lambda **kw: api)
    monkeypatch.setattr(serve, "today", lambda: "2026-12-02")
    assert run.main(_c2(tmp_path, "--probe-iteration", "4", "--limit", "2")) == 0
    out = tmp_path / "c2-probe-p04-k04.jsonl"
    head, *rows = [json.loads(line) for line in out.read_text().splitlines()]
    assert (head["kind"], head["model"], head["engine"]["date"]) == ("c2-probe", C2, "2026-12-02")
    assert head["prompt_ids"] == [r["prompt_id"] for r in rows] == prompts.slice_ids(4, INST)[:2]
    assert [len(r["attempts"]) for r in rows] == [1, 1]  # CLEAN passes at once
    assert len(api.requests) == 2
    assert len((tmp_path / "c2-probe-p04-k04.spend.jsonl").read_text().splitlines()) == 2
    with pytest.raises(FileRefused):
        records.read_run(out)  # not a run file, so the scorer can't read it
    assert run.main(_c2(tmp_path, "--probe-iteration", "4", "--limit", "2")) == 2  # a probe runs once
    assert len(api.requests) == 2


def test_the_final_tests_c2_run_resumes_on_the_date_it_started(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    api = FakeAPI([Message() for _ in range(3)])
    pool = {p["id"]: p for p in prompts.tuning_pool()}
    sealed = [pool[i] for i in TEST_IDS[:3]]  # stand-ins: the sealed file is never opened here
    source = {"source": "test", "sha256": PROV["frozen"]["stage1b"]["prompts_test"], "ids": TEST_IDS[:3]}
    monkeypatch.setattr(run, "provenance", lambda: PROV)
    monkeypatch.setattr(serve.anthropic, "Anthropic", lambda **kw: api)
    monkeypatch.setattr(run, "choose_prompts", lambda *a, **kw: (sealed[: len(api.requests) + 2], source))
    monkeypatch.setattr(serve, "today", lambda: "2026-12-02")
    assert run.main(_c2(tmp_path, "--test", "stood-in")) == 0
    out = tmp_path / f"p04-test-{C2}-C2.jsonl"
    head, samples = records.read_run(out)
    assert (head["run"], head["arm"], head["model"]) == (
        {"what": "c2", "split": "test", "iteration": None}, "C2", {"id": C2, "provider": "anthropic"})  # fmt: skip
    assert (head["engine"]["provider"], head["engine"]["date"], head["decoding"]["spend_cap_usd"]) == (
        "anthropic", "2026-12-02", 5.0)  # fmt: skip
    assert head["pack"]["sha256"] == INST.final_test["pack_sha256"]
    assert len(samples) == 2
    monkeypatch.setattr(serve, "today", lambda: "2026-12-03")  # a resume the next day keeps the first date
    assert run.main(_c2(tmp_path, "--test", "stood-in")) == 0
    head, samples = records.read_run(out)
    assert (head["engine"]["date"], len(samples), len(api.requests)) == ("2026-12-02", 3, 3)


def test_the_cap_stops_a_run_before_its_first_request(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    api = FakeAPI([Message()])
    monkeypatch.setattr(run, "provenance", lambda: PROV)
    monkeypatch.setattr(serve.anthropic, "Anthropic", lambda **kw: api)
    assert run.main(_c2(tmp_path, "--probe-iteration", "4", "--limit", "1", cap="0.5")) == 2
    assert "O109" in capsys.readouterr().err
    assert api.requests == []


@pytest.mark.parametrize(
    ("argv", "why"),
    [
        (["--test", "never-read", "--limit", "3"], "--limit is for a probe"),
        (["--test", "never-read", "--pack-swap"], "frozen pack"),
        (["--test", "never-read", "--model-swap"], "O109"),
    ],
)
def test_a_c2_test_run_refuses_a_limit_another_pack_or_another_model_before_any_request(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], argv: list[str], why: str
) -> None:
    monkeypatch.setattr(run, "provenance", lambda: PROV)
    monkeypatch.setattr(serve.anthropic, "Anthropic", lambda **kw: pytest.fail("no client is made"))
    args = _c2(tmp_path, *[a for a in argv if not a.endswith("-swap")])
    if "--pack-swap" in argv:
        args[args.index(str(PACK_04))] = str(PACK_01)
    if "--model-swap" in argv:
        args[args.index(C2)] = "claude-opus-5-5"
    assert run.main(args) == 2
    assert why in capsys.readouterr().err
    assert list(tmp_path.iterdir()) == []


def test_a_b_arm_test_run_on_another_pack_is_refused_before_the_weights_or_the_server(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(run, "provenance", lambda: PROV)
    monkeypatch.setattr(generate, "check_weights", lambda *a: pytest.fail("the weights aren't read"))
    argv = ["b-arms", "--endpoint", "never-contacted", "--model", "S", "--weights-sha256", "w", "--out-dir",
            str(tmp_path / "o"), "--pack", str(PACK_01), "--test", "never-read"]  # fmt: skip
    assert run.main(argv) == 2
    assert "frozen pack" in capsys.readouterr().err


def test_an_api_error_after_the_sdks_retries_stops_the_run_for_a_resume(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    class Down(FakeAPI):
        def create(self, **request: Any) -> Message:
            raise anthropic.APIConnectionError(request=httpx2.Request("POST", "https://api.invalid/v1/messages"))

    monkeypatch.setattr(run, "provenance", lambda: PROV)
    monkeypatch.setattr(serve.anthropic, "Anthropic", lambda **kw: Down([]))
    assert run.main(_c2(tmp_path, "--probe-iteration", "4", "--limit", "1")) == 3
    assert "stopped by the API" in capsys.readouterr().err
