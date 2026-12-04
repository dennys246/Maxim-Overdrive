"""C2's hosted client (brief §6; O109, O110): the request it sends, the reply it reads, its spend ledger and its run,
against a stand-in for the API. No test calls a model (plan §7)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import anthropic
import generate
import httpx2
import pytest
from _support import (
    ARMS_YAML,
    C2_MODEL,
    CLEAN,
    INST,
    PROV,
    TEST_IDS,
    FakeAPI,
    FakeModel,
    Message,
    Raw,
    Usage,
    box,
    pack_for,
    part,
    r1,
)
from specgen1b import hosted, loop, prompts, records, run, serve
from specgen1b.arms import ARMS
from specgen1b.check import check_attempt
from specgen1b.reply import DECLINED
from specgen1b.strict import FileRefused

C2 = C2_MODEL
PACK_04 = Path(run.__file__).parent / "packs" / "pack_04.yaml"
PACK_01 = Path(run.__file__).parent / "packs" / "pack_01.yaml"
# CLEAN with a part name r1's pattern forbids: the API can't hold patterns, so only the full-schema check stops it.
OFF_SCHEMA = r1(
    [part("SEAT!!", ["floor"]), part("b", [0])],
    box([0, 0, 0], [20, 20, 20], part=0),
    box([0, 0, 20], [20, 20, 40], part=1),
)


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


def _chat(tmp_path: Path, replies: list[Message | Raw], cap: float = 10.0) -> tuple[Any, FakeAPI, hosted.Spend]:
    api = FakeAPI(replies)
    meter = hosted.Spend.open(tmp_path / "l.spend.jsonl", cap, C2)
    chat, _ = serve.hosted(api, C2, meter)
    return chat, api, meter


def _sample(chat: Any) -> list[dict[str, Any]]:
    return loop.run_sample(chat, pack=pack_for("test"), arm=ARMS["C2"], prompt_text="a chair", seed=0, inst=INST,
                           arms_yaml=ARMS_YAML)  # fmt: skip


# --- the request ------------------------------------------------------------------------------------------------


def test_the_request_keeps_the_turns_and_drops_only_the_sampling_the_model_takes_none_of() -> None:
    body = _body()
    req = hosted.request(body, model=C2)
    assert req["system"] == body["messages"][0]["content"]
    assert req["messages"] == body["messages"][1:]  # the examples and the prompt, unchanged
    assert set(req) == {"model", "max_tokens", "system", "messages", "output_config"}
    assert (req["model"], req["max_tokens"], req["output_config"]["effort"]) == (C2, 16_000, "high")
    schema = req["output_config"]["format"]["schema"]
    assert req["output_config"]["format"]["type"] == "json_schema"
    assert not _keys(schema) & {"minimum", "maximum", "maxItems", "pattern"}  # the API takes none of them
    assert {"enum", "anyOf"} <= _keys(schema)  # what it takes stays a constraint
    assert "format" not in hosted.request(_body(constrained=False), model=C2)["output_config"]


@pytest.mark.parametrize(
    "change",
    [
        lambda b: b.update(logit_bias={}),  # a key C2 would drop unseen
        lambda b: b["messages"].pop(0),  # no system turn first
        lambda b: b["messages"].append({"role": "tool", "content": "x"}),
        lambda b: b.update(messages=b["messages"][:1]),  # a system turn and nothing to answer
        lambda b: b["messages"].extend([{"role": "assistant", "content": " "}, {"role": "user", "content": "x"}]),
    ],
)
def test_a_body_c2_cant_send_whole_is_refused(change: Any) -> None:
    body = _body()
    change(body)
    with pytest.raises(ValueError, match="C2"):
        hosted.request(body, model=C2)


# --- the reply --------------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("stop", "finish"),
    [("end_turn", "stop"), ("stop_sequence", "stop"), ("max_tokens", "length"), ("refusal", "refusal")],
)
def test_a_reply_is_its_text_its_finish_in_the_loops_words_and_every_token(stop: str, finish: str) -> None:
    usage = Usage(input_tokens=10, output_tokens=7, cache_creation_input_tokens=3, cache_read_input_tokens=2)
    assert hosted.reply(Message("{}", stop_reason=stop, usage=usage), model=C2) == generate.Reply(
        "{}", finish, 0, 15, 7
    )


def test_a_stop_at_the_context_window_is_an_overflow_as_a_local_servers_is() -> None:
    # Determinism review SF3: recorded as truncated, never a stop that a resume would redraw.
    r = hosted.reply(Message("", stop_reason="model_context_window_exceeded"), model=C2)
    assert (r.context_overflow, r.prompt_tokens, r.completion_tokens) == (True, 3000, 2000)


def test_a_reply_from_another_model_or_for_a_stop_a_run_never_asks_for_is_refused() -> None:
    with pytest.raises(hosted.HostedReplyRefused, match="answered"):
        hosted.reply(Message(CLEAN, model="claude-opus-5-5"), model=C2)
    for stop in ("tool_use", "pause_turn", None):
        with pytest.raises(hosted.HostedReplyRefused, match="stopped"):
            hosted.reply(Message(CLEAN, stop_reason=stop), model=C2)


def test_a_decline_ends_the_sample_and_no_empty_turn_is_ever_sent(tmp_path: Path) -> None:
    # Executor review B1 (O110): a decline before any text ended in an empty assistant turn, which the API refuses.
    chat, api, _ = _chat(tmp_path, [Message("", stop_reason="refusal"), Message(CLEAN)])
    attempts = _sample(chat)
    assert [(a["finish"], a["klass"], a["fed_back"]) for a in attempts] == [("refusal", DECLINED, None)]
    assert len(api.requests) == 1


def test_a_truncated_reply_reads_as_the_loop_reads_any() -> None:
    reply = hosted.reply(Message("", stop_reason="max_tokens"), model=C2)
    assert check_attempt(reply.content, reply.finish, arm=ARMS["C2"], grammar=True, inst=INST,
                         arms_yaml=ARMS_YAML).klass == "truncated"  # fmt: skip


def test_c2_is_held_to_the_arms_full_schema_in_the_loop_and_in_the_scorer(tmp_path: Path) -> None:
    # Trust review S3 (O110): the API can't hold r1's patterns, bounds or lengths, so this side does.
    args = {"arm": ARMS["C2"], "grammar": True, "inst": INST, "arms_yaml": ARMS_YAML}
    assert check_attempt(OFF_SCHEMA, "stop", **args).m1_pass  # without the full schema, it would pass
    full = pack_for("test").schema(ARMS["C2"])
    assert check_attempt(OFF_SCHEMA, "stop", **args, schema=full).klass == "parse_failure"
    assert check_attempt(CLEAN, "stop", **args, schema=full).m1_pass
    chat, _, _ = _chat(tmp_path, [Message(OFF_SCHEMA), Message(CLEAN)])
    attempts = _sample(chat)
    assert [a["klass"] for a in attempts] == ["parse_failure", "accepted"]  # fed back, then fixed


# --- the spend ledger -------------------------------------------------------------------------------------------


def test_each_call_is_reserved_then_settled_and_a_restart_counts_both(tmp_path: Path) -> None:
    chat, api, meter = _chat(tmp_path, [Message(CLEAN, usage=Usage(100_000, 10_000))])
    chat(_body())
    assert meter.spent_usd == pytest.approx(1.2)  # $0.80 in and $0.40 out
    lines = [json.loads(x) for x in meter.ledger.read_text().splitlines()]
    assert [set(x) for x in lines] == [{"call", "reserved_usd"}, {"call", "settled_usd"}]
    again = hosted.Spend.open(meter.ledger, 10.0, C2)
    assert (again.spent_usd, again.calls) == (pytest.approx(1.2), 1)
    assert len(api.requests) == 1


def test_a_call_never_settled_stays_at_its_worst_case_and_retries_are_charged(tmp_path: Path) -> None:
    chat, _, meter = _chat(tmp_path, [Raw(Message(CLEAN, usage=Usage(0, 0)), retries_taken=2)])
    req = hosted.request(_body(), model=C2)
    chat(_body())
    assert meter.spent_usd == pytest.approx(2 * meter.worst_try(req))  # two timed-out tries, each perhaps billed
    meter.reserve(req)  # a call whose reply never came: a crash, or an error after the client's retries
    restarted = hosted.Spend.open(meter.ledger, 10.0, C2)
    assert restarted.spent_usd == pytest.approx(5 * meter.worst_try(req))


def test_the_cap_refuses_a_call_whose_worst_case_could_pass_it_and_writes_nothing(tmp_path: Path) -> None:
    req = hosted.request(_body(), model=C2)
    worst = hosted.Spend.open(tmp_path / "a.jsonl", 10.0, C2).worst_try(req) * (1 + hosted.MAX_RETRIES)
    hosted.Spend.open(tmp_path / "b.jsonl", worst + 0.01, C2).reserve(req)
    tight = hosted.Spend.open(tmp_path / "c.jsonl", worst - 0.01, C2)
    with pytest.raises(hosted.SpendCapReached, match="isn't made"):
        tight.reserve(req)
    assert not tight.ledger.exists()


@pytest.mark.parametrize(
    "line",
    [
        '{"call": 1, "reserved_usd": NaN}',
        '{"call": 1, "reserved_usd": -1.0}',
        '{"call": 1, "reserved_usd": 1}',  # a whole number, never a cost this code writes
        '{"call": 0, "reserved_usd": 1.0}',
        '{"call": 1.0, "reserved_usd": 1.0}',
        '{"call": 1, "reserved_usd": 1.0, "x": 1}',
        '{"call": 1}',
        '{"call": 1, "reserved_usd": 1.0}\n{"call": 1, "reserved_usd": 1.0}',
        '{"call": 1, "settled_usd": 1.0}',
        '{"call": 1, "reserved_usd": 1.0, "reserved_usd": 2.0}',
        "[1, 2]",
        "not json",
    ],
)
def test_a_ledger_that_isnt_this_codes_is_refused_never_read_open(tmp_path: Path, line: str) -> None:
    # Trust review S1: a NaN or negative line would have switched the cap off.
    ledger = tmp_path / "l.jsonl"
    ledger.write_text(line + "\n")
    with pytest.raises(FileRefused):
        hosted.Spend.open(ledger, 10.0, C2)


def test_a_torn_last_ledger_line_is_cut_and_the_rest_still_counts(tmp_path: Path) -> None:
    ledger = tmp_path / "l.jsonl"
    ledger.write_text('{"call": 1, "reserved_usd": 1.5}\n{"call": 1, "settled')
    assert hosted.Spend.open(ledger, 10.0, C2).spent_usd == pytest.approx(1.5)


@pytest.mark.parametrize(("cap", "model"), [(0.0, C2), (-1.0, C2), (float("inf"), C2), (float("nan"), C2), (5.0, "m")])
def test_a_cap_that_isnt_a_positive_number_or_a_model_without_a_price_is_refused(
    tmp_path: Path, cap: float, model: str
) -> None:
    with pytest.raises(hosted.HostedNotBuilt):
        hosted.Spend.open(tmp_path / "l.jsonl", cap, model)


def test_a_call_is_settled_before_its_reply_is_read_so_a_refused_reply_still_counts(tmp_path: Path) -> None:
    chat, _, meter = _chat(tmp_path, [Message(CLEAN, model="other")])
    with pytest.raises(hosted.HostedReplyRefused):
        chat(_body())
    assert meter.spent_usd == pytest.approx(0.104)  # 3,000 in and 2,000 out at $8 and $40 a million


def test_the_client_refuses_another_provider_or_a_missing_key_with_the_real_sdk(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Delta 1, SF-1: the SDK makes a keyless client and fails only at the first request, so the check is ours.
    with pytest.raises(hosted.HostedNotBuilt, match="client for"):
        serve.client("openai")
    for unset in ("", "  "):
        monkeypatch.setenv("ANTHROPIC_API_KEY", unset)
        with pytest.raises(hosted.HostedNotBuilt, match="ANTHROPIC_API_KEY"):
            serve.client("anthropic")
    monkeypatch.delenv("ANTHROPIC_API_KEY")
    with pytest.raises(hosted.HostedNotBuilt, match="ANTHROPIC_API_KEY"):
        serve.client("anthropic")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "stood-in")  # never sent: the client is made, no call is
    made = serve.client("anthropic")
    assert isinstance(made, anthropic.Anthropic)
    assert made.max_retries == hosted.MAX_RETRIES


# --- the run ----------------------------------------------------------------------------------------------------


def _c2(tmp_path: Path, *extra: str) -> list[str]:
    return ["c2", "--provider", "anthropic", "--hosted-model", C2, "--pack", str(PACK_04), "--out-dir", str(tmp_path),
            *extra]  # fmt: skip


def _stand_in(monkeypatch: pytest.MonkeyPatch, api: Any, tmp_path: Path, date: str = "2026-12-02") -> None:
    """The run's provenance, key, API, date and the final test's ledger place, stood in (no write leaves tmp_path)."""
    monkeypatch.setattr(run, "provenance", lambda: PROV)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "stood-in")
    monkeypatch.setattr(run, "C2_LEDGERS", tmp_path / "ledgers")
    monkeypatch.setattr(serve.anthropic, "Anthropic", lambda **kw: api)
    monkeypatch.setattr(serve, "today", lambda: date)


def _sealed(monkeypatch: pytest.MonkeyPatch, n: int) -> list[str]:
    """Stand-in test prompts (the sealed file is never opened in a test), and a record of each time they're read."""
    pool = {p["id"]: p for p in prompts.tuning_pool()}
    source = {"source": "test", "sha256": PROV["frozen"]["stage1b"]["prompts_test"], "ids": TEST_IDS[:n]}
    read: list[str] = []

    def choose(*a: Any, **kw: Any) -> Any:
        read.append("read")
        return [pool[i] for i in TEST_IDS[:n]], source

    monkeypatch.setattr(run, "choose_prompts", choose)
    return read


def test_a_probe_writes_a_file_no_scorer_reads_and_runs_once(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    api = FakeAPI([Message(CLEAN), Message(CLEAN)])
    _stand_in(monkeypatch, api, tmp_path)
    probe = _c2(tmp_path, "--probe-iteration", "4", "--limit", "2", "--spend-cap-usd", "10")
    assert run.main(probe) == 0
    out = tmp_path / "c2-probe-p04-k04.jsonl"
    head, *rows = [json.loads(line) for line in out.read_text().splitlines()]
    assert (head["kind"], head["model"], head["iteration"], head["engine"]["date"]) == ("c2-probe", C2, 4, "2026-12-02")
    assert (head["pack_sha256"], head["decoding"]["spend_cap_usd"]) == (INST.final_test["pack_sha256"], 10.0)
    assert head["prompt_ids"] == [r["prompt_id"] for r in rows] == prompts.slice_ids(4, INST)[:2]
    assert len(api.requests) == 2
    with pytest.raises(FileRefused):
        records.read_run(out)  # not a run file, so the scorer can't read it
    assert run.main(probe) == 2  # a probe runs once
    assert len(api.requests) == 2


class _Flaky(FakeAPI):
    """The scripted messages, then a dropped connection: a run stopped part way."""

    def create(self, **request: Any) -> Raw:
        if not self.replies:
            raise anthropic.APIConnectionError(request=httpx2.Request("POST", "https://api.invalid/v1/messages"))
        return super().create(**request)


def test_the_final_tests_c2_run_resumes_after_a_torn_line_on_the_date_it_started(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    api = _Flaky([Message(CLEAN), Message(CLEAN)])
    _stand_in(monkeypatch, api, tmp_path)
    _sealed(monkeypatch, 3)
    assert run.main(_c2(tmp_path, "--test", "stood-in")) == 3  # two samples, then the API drops
    out = tmp_path / f"p04-test-{C2}-C2.jsonl"
    head, samples = records.read_run(out)
    assert (head["run"], head["arm"], head["model"]) == (
        {"what": "c2", "split": "test", "iteration": None}, "C2", {"id": C2, "provider": "anthropic"})  # fmt: skip
    assert (head["engine"]["date"], head["decoding"]["spend_cap_usd"]) == ("2026-12-02", 150.0)
    assert head["decoding"]["schema_sent_digest"] == hosted.sent_schema_digest(pack_for("test").schema(ARMS["C2"]))
    assert len(samples) == 2
    out.write_text(out.read_text() + '{"kind": "sam')  # a stop mid-write (review: Executor S1, Wire S2, Det SF1)
    api.replies.append(Message(CLEAN))
    _stand_in(monkeypatch, api, tmp_path, date="2026-12-03")  # and the resume comes the next day
    assert run.main(_c2(tmp_path, "--test", "stood-in")) == 0
    head, samples = records.read_run(out)
    assert (head["engine"]["date"], len(samples)) == ("2026-12-02", 3)
    assert len(api.requests) == 3  # the dropped call never reached the API's log here
    assert (
        hosted.Spend.open(
            tmp_path / "ledgers" / f"c2-test-{INST.final_test['pack_sha256'][:16]}-{C2}.spend.jsonl", 150.0, C2
        ).calls
        == 4
    )  # but the ledger still holds it


@pytest.mark.parametrize(
    ("extra", "why"),
    [
        (["--test", "t", "--limit", "3"], "--limit and --spend-cap-usd are a probe's"),
        (["--test", "t", "--spend-cap-usd", "1000"], "--limit and --spend-cap-usd are a probe's"),
        (["--test", "t", "PACK"], "frozen pack"),
        (["--test", "t", "MODEL"], "O109"),
        (["--test", "t", "NOKEY"], "ANTHROPIC_API_KEY"),
        (["--probe-iteration", "4", "--limit", "1"], "a probe names its cap"),
        (["--probe-iteration", "4", "--spend-cap-usd", "10.5"], "a probe names its cap"),
        (["--probe-iteration", "4", "--spend-cap-usd", "5", "--limit", "0"], "from 1"),
        (["--probe-iteration", "99", "--spend-cap-usd", "5"], "no prompts"),
    ],
)
def test_c2_refuses_before_any_request_and_a_test_run_before_any_test_prompt_is_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], extra: list[str], why: str
) -> None:
    # Trust review S2: every refusal comes before the sealed file is read, a missing key included.
    api = FakeAPI([])
    _stand_in(monkeypatch, api, tmp_path)
    read = _sealed(monkeypatch, 1) if "--test" in extra else []  # a probe reads the real slice
    if "NOKEY" in extra:
        monkeypatch.delenv("ANTHROPIC_API_KEY")
    argv = _c2(tmp_path, *[a for a in extra if a not in ("PACK", "MODEL", "NOKEY")])
    if "PACK" in extra:
        argv[argv.index(str(PACK_04))] = str(PACK_01)
    if "MODEL" in extra:
        argv[argv.index(C2)] = "claude-opus-5-5"
    assert run.main(argv) == 2
    assert why in capsys.readouterr().err
    assert (read, api.requests) == ([], [])
    assert not list(tmp_path.rglob("*.spend.jsonl"))  # delta 2, N3: no reservation is written before a refusal


def test_a_b_arm_test_run_on_another_pack_is_refused_before_the_weights_or_the_server(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(run, "provenance", lambda: PROV)
    monkeypatch.setattr(generate, "check_weights", lambda *a: pytest.fail("the weights aren't read"))
    argv = ["b-arms", "--endpoint", "never-contacted", "--model", "S", "--weights-sha256", "w", "--out-dir",
            str(tmp_path / "o"), "--pack", str(PACK_01), "--test", "never-read"]  # fmt: skip
    assert run.main(argv) == 2
    assert "frozen pack" in capsys.readouterr().err


def test_an_api_error_after_the_clients_retries_stops_the_run_and_its_call_stays_reserved(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    class Down(FakeAPI):
        def create(self, **request: Any) -> Raw:
            raise anthropic.APIConnectionError(request=httpx2.Request("POST", "https://api.invalid/v1/messages"))

    _stand_in(monkeypatch, Down([]), tmp_path)
    assert run.main(_c2(tmp_path, "--probe-iteration", "4", "--limit", "1", "--spend-cap-usd", "5")) == 3
    assert "stopped by the API" in capsys.readouterr().err
    ledger = hosted.Spend.open(tmp_path / "c2-probe-p04-k04.spend.jsonl", 5.0, C2)
    assert (ledger.calls, ledger.spent_usd > 0) == (1, True)


def test_the_final_tests_cap_holds_across_runs_in_any_directory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Delta 1, SF-2 (O110 (4)): a rerun into a new --out-dir counts against the same $150.
    api = FakeAPI([Message(CLEAN), Message(CLEAN)])
    _stand_in(monkeypatch, api, tmp_path)
    _sealed(monkeypatch, 1)
    assert run.main(_c2(tmp_path / "first", "--test", "stood-in")) == 0
    assert run.main(_c2(tmp_path / "second", "--test", "stood-in")) == 0
    ledger = hosted.Spend.open(
        tmp_path / "ledgers" / f"c2-test-{INST.final_test['pack_sha256'][:16]}-{C2}.spend.jsonl", 150.0, C2
    )
    assert (ledger.calls, ledger.spent_usd) == (2, pytest.approx(0.208))  # both runs' calls in one ledger
    assert not list((tmp_path / "first").glob("*.spend.jsonl"))


def test_an_empty_hosted_reply_ends_the_sample(tmp_path: Path) -> None:
    # Delta 1, S1/NIT-1 (O110): an empty reply can't be fed back as a turn, so it ends the sample as a parse failure.
    for n, empty in enumerate(("", "  \n")):
        (tmp_path / str(n)).mkdir()
        chat, api, _ = _chat(tmp_path / str(n), [Message(empty), Message(CLEAN)])
        attempts = _sample(chat)
        assert [(a["klass"], a["fed_back"]) for a in attempts] == [("parse_failure", None)]
        assert len(api.requests) == 1


def test_a_refusal_finish_is_a_decline_only_for_a_hosted_arm() -> None:
    # Delta 1, Arch N1: O110's rule is C2's; a local reply with that finish reads as any unreadable reply.
    args = {"grammar": True, "inst": INST, "arms_yaml": ARMS_YAML}
    assert check_attempt("", "refusal", arm=ARMS["B2"], **args).klass == "parse_failure"
    full = pack_for("test").schema(ARMS["C2"])
    assert check_attempt("", "refusal", arm=ARMS["C2"], **args, schema=full).klass == DECLINED


@pytest.mark.parametrize(
    "mutate",
    [
        lambda t: t.replace("[0, 0, 20]", "[0, 0, 20.0]"),  # a float where r1 has an integer
        lambda t: t.replace('"format": "r1",', '"format": "r1", "format": "r1",'),  # a repeated key
    ],
)
def test_c2_is_held_to_json_integers_and_unrepeated_keys_as_r1s_grammar_holds_b2(mutate: Any) -> None:
    # Delta 1, NIT-2: JSON Schema counts 20.0 an integer, and the parse keeps the last of a repeated key.
    off = mutate(CLEAN)
    assert off != CLEAN
    full = pack_for("test").schema(ARMS["C2"])
    c = check_attempt(off, "stop", arm=ARMS["C2"], grammar=True, inst=INST, arms_yaml=ARMS_YAML, schema=full)
    assert c.klass == "parse_failure"
