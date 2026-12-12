"""Step 2's harness (plan step 2): engine configurations, the request body, one call's record, the host's connection
and clock, and the replay check, run end to end against a stub server on a localhost port 0 that answers with a
stage 1b dev run's recorded replies. No test calls a model."""

from __future__ import annotations

import copy
import json
import threading
from collections.abc import Iterator, Mapping
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

import generate
import protocol
import pytest
from specgen1b import loop
from specgen1b.strict import FileRefused, read_jsonl
from specgen1c import calls, host, records, replay, request, seeds
from specgen1c.engine import ServerRefused, check_server, engine, load_engines, read_engines

from simcore.core.digest import digest

ARMS_YAML: dict[str, Any] = protocol.load_arms()
RUN = Path(replay.PACKS_1B).parent / "runs" / "k04" / "p04-tuning-k04-S-B3.jsonl"
ROWS = read_jsonl(RUN)
MESSAGES = [{"role": "system", "content": "s"}, {"role": "user", "content": "u"}]
E1 = engine("engine-1")
Stub = tuple[str, list[bytes], list[tuple[int, bytes]]]  # the stub server's URL, requests received, answers to give


def fixed_clock(*readings: float) -> host.Clock:
    it = iter(readings)
    return lambda: next(it)


# --- engine.yaml -----------------------------------------------------------------------------------------------------


def test_engine_1_is_stage_1b_s_engine_and_output_cap_as_it_ran() -> None:
    assert (E1.llama_cpp, E1.server_flags) == (ARMS_YAML["engine"]["llama_cpp"], ARMS_YAML["engine"]["server_flags"])
    assert E1.max_output_tokens == ARMS_YAML["sampling"]["max_output_tokens"]
    assert (E1.n_ctx, E1.slots) == (generate.FROZEN_N_CTX, generate.FROZEN_SLOTS)
    assert ROWS[0]["engine"] == {"llama_cpp": E1.llama_cpp, "server_flags": E1.server_flags}
    assert E1.build_info == ROWS[0]["runtime"] == "b10621-c1d0e7a00"


def test_engine_2_holds_the_longest_r_prompt_and_its_output_cap() -> None:
    e2 = engine("engine-2")
    assert e2.n_ctx >= 10_082 + e2.max_output_tokens  # brief §6: stage 1b's longest R prompt plus the cap
    assert e2.digest() != E1.digest()
    assert e2.digest() == digest(e2.record())


def _engines(tmp_path: Path, entry: object, *, name: object = "engine-1", head: str = "") -> Path:
    doc = {"format": "specgen1c-engine", "version": 1, "engines": {name: entry}}
    path = tmp_path / "engine.yaml"
    path.write_text(head + json.dumps(doc))
    return path


def _entry(**over: object) -> dict[str, object]:
    base: dict[str, object] = {k: v for k, v in E1.record().items() if k != "name"}
    return {**base, **over}


@pytest.mark.parametrize(
    ("entry", "match"),
    [
        ("text", "a mapping is required"),
        (_entry(extra=1), "extra"),
        (_entry(what=" "), "are text"),
        (_entry(llama_cpp="10621"), "build <number>"),
        (_entry(n_ctx=True), "whole numbers above 0"),
        (_entry(slots=0), "whole numbers above 0"),
        (_entry(n_ctx=8192), "-c and --parallel"),
        (_entry(server_flags="--jinja -c 16384 -c 16384 --parallel 1"), "-c and --parallel"),
        (_entry(server_flags="--parallel 1 -c"), "-c and --parallel"),
        (_entry(max_output_tokens=16384), "room for a prompt"),
    ],
)
def test_an_engine_entry_is_refused(tmp_path: Path, entry: object, match: str) -> None:
    with pytest.raises(FileRefused, match=match):
        read_engines(_engines(tmp_path, entry))


def test_an_engine_file_is_refused_by_its_header_and_names(tmp_path: Path) -> None:
    with pytest.raises(FileRefused, match="engine-<n>"):
        read_engines(_engines(tmp_path, _entry(), name="engine-01"))
    path = tmp_path / "e.yaml"
    for doc, match in [
        ({"format": "other", "version": 1, "engines": {}}, "isn't 'specgen1c-engine'"),
        ({"format": "specgen1c-engine", "version": 2, "engines": {}}, "version"),
        ({"format": "specgen1c-engine", "version": 1, "engines": {}}, "at least one entry"),
        ({"format": "specgen1c-engine", "version": 1}, "engines"),
    ]:
        path.write_text(json.dumps(doc))
        with pytest.raises(FileRefused, match=match):
            read_engines(path)
    with pytest.raises(FileRefused, match="has no 'engine-9'"):
        engine("engine-9")
    assert set(load_engines()) == {"engine-1", "engine-2"}


PROPS: dict[str, Any] = {
    "build_info": "b10621-c1d0e7a00",
    "model_path": "/models/Qwen3.5-4B-Q8_0.gguf",
    "default_generation_settings": {"n_ctx": 16384},
    "total_slots": 1,
}


def test_a_server_is_held_to_its_engine_entry() -> None:
    assert check_server(PROPS, E1, "Qwen3.5-4B-Q8_0.gguf") == "b10621-c1d0e7a00"
    cases: list[tuple[dict[str, Any], str]] = [
        ({"build_info": "b1-x"}, "is build"),
        ({"model_path": "/m/other.gguf"}, "another model file"),
        ({"default_generation_settings": None}, "context is None"),
        ({"default_generation_settings": {"n_ctx": 32768}}, "context is 32768"),
        ({"total_slots": 2}, "2 slots"),
    ]
    for over, match in cases:
        with pytest.raises(ServerRefused, match=match):
            check_server({**PROPS, **over}, E1, "Qwen3.5-4B-Q8_0.gguf")


# --- request.py ------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("schema", [None, {"type": "object"}])
def test_the_body_at_engine_1_thinking_off_is_stage_1b_s_byte_for_byte(schema: Mapping[str, Any] | None) -> None:
    ours = request.body(
        messages=MESSAGES, seed=7, engine=E1, decoding=request.decoding(ARMS_YAML), thinking=False, schema=schema
    )
    assert json.dumps(ours) == json.dumps(loop.request_body(ARMS_YAML, MESSAGES, 7, schema))


def test_thinking_on_is_asked_for_and_the_cap_is_the_engine_s() -> None:
    ours = request.body(
        messages=MESSAGES, seed=7, engine=engine("engine-2"), decoding=request.decoding(ARMS_YAML), thinking=True,
        schema=None,
    )  # fmt: skip
    assert ours["chat_template_kwargs"] == {"enable_thinking": True}
    assert ours["max_tokens"] == 20480


# --- calls.py --------------------------------------------------------------------------------------------------------


def _answer(message: Mapping[str, Any], finish: object = "stop", usage: object = None) -> bytes:
    usage = {"prompt_tokens": 12, "completion_tokens": 5} if usage is None else usage
    return json.dumps({"choices": [{"message": dict(message), "finish_reason": finish}], "usage": usage}).encode()


def test_a_reply_and_its_thinking_are_kept_apart_and_recorded() -> None:
    raw = _answer({"content": '{"a":1}', "reasoning_content": "first, the legs"})
    c = calls.from_answer(200, raw, messages=MESSAGES, wall_s=1.23456)
    assert (c.content, c.reasoning, c.reasoning_chars, c.finish) == ('{"a":1}', "first, the legs", 15, "stop")
    assert c.reply() == generate.Reply('{"a":1}', "stop", 15, 12, 5)
    rec = c.record(role="geometry", round_=None, attempt=0, seed=seeds.call_seed(0, "geometry"))
    assert set(rec) == records.CALL_KEYS
    assert rec["wall_s"] == 1.235
    assert rec["reasoning"] == "first, the legs"
    assert rec["messages_digest"] == digest(MESSAGES)
    records.check_call(rec, 0, "call")  # the record the run reader takes


def test_a_reply_without_content_or_usage_reads_as_empty_and_unknown() -> None:
    c = calls.from_answer(200, _answer({}, finish=None, usage="none"), messages=MESSAGES, wall_s=None)
    assert (c.content, c.reasoning, c.finish, c.prompt_tokens, c.wall_s) == ("", None, None, None, None)
    c = calls.from_answer(200, b'{"choices": [{"message": "x"}]}', messages=MESSAGES, wall_s=0.0)
    assert c.content == ""
    assert c.record(role="list", round_=None, attempt=0, seed=0)["wall_s"] == 0.0


def test_a_context_overflow_is_an_empty_call_that_says_so() -> None:
    raw = json.dumps({"error": {"type": calls.OVERFLOW_TYPE, "message": "too long"}}).encode()
    c = calls.from_answer(400, raw, messages=MESSAGES, wall_s=0.5)
    assert c.context_overflow
    assert c.content == ""
    assert c.reply().context_overflow


@pytest.mark.parametrize(
    ("status", "raw", "match"),
    [
        (400, b'{"error": {"type": "invalid_request_error"}}', "answered 400"),
        (500, b"not json", "answered 500: not json"),
        (400, b'{"error": "x"}', "answered 400"),
        (400, b"\xff", "answered 400"),
        (503, b"x" * 400, "x…$"),
        (200, b"\xff", "isn't JSON"),
        (200, b"[]", "no choice"),
        (200, b'{"choices": []}', "no choice"),
        (200, b'{"choices": [1]}', "no choice"),
        (200, _answer({"content": 3}), "int, not text"),
        (200, _answer({"content": "x"}, usage={"prompt_tokens": -1}), "not a whole number"),
        (200, _answer({"content": "x"}, usage={"completion_tokens": True}), "not a whole number"),
    ],
)
def test_an_answer_that_is_not_a_reply_fails_the_call(status: int, raw: bytes, match: str) -> None:
    with pytest.raises(calls.CallFailed, match=match):
        calls.from_answer(status, raw, messages=MESSAGES, wall_s=0.1)


@pytest.mark.parametrize("wall_s", [-0.1, float("nan"), float("inf")])
def test_a_wall_time_is_a_finite_time_of_at_least_zero(wall_s: float) -> None:
    with pytest.raises(ValueError, match="wall_s"):
        calls.from_answer(200, _answer({"content": "x"}), messages=MESSAGES, wall_s=wall_s)


# --- host.py ---------------------------------------------------------------------------------------------------------


def test_a_call_sends_the_body_as_stage_1_does_and_times_it_on_the_clock_it_is_given() -> None:
    sent: list[tuple[str, bytes]] = []

    def post(path: str, data: bytes) -> tuple[int, bytes]:
        sent.append((path, data))
        return 200, _answer({"content": "ok"})

    body = {"messages": MESSAGES, "seed": 1}
    c = host.call(post, body, clock=fixed_clock(10.0, 12.5))
    assert sent == [("/v1/chat/completions", json.dumps(body).encode("utf-8"))]
    assert (c.content, c.wall_s) == ("ok", 2.5)


def test_the_wall_clock_moves_forward() -> None:
    first = host.wall_clock()
    assert host.wall_clock() >= first


@pytest.fixture
def stub() -> Iterator[Stub]:
    """A llama-server stand-in on 127.0.0.1, port 0: ``/props`` is PROPS, and each POST is answered by the next of
    ``answers`` (status, body), its request kept in ``received``."""
    received: list[bytes] = []
    answers: list[tuple[int, bytes]] = []

    class Handler(BaseHTTPRequestHandler):
        def _send(self, status: int, data: bytes) -> None:
            self.send_response(status)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self) -> None:
            self._send(200, json.dumps(PROPS).encode())

        def do_POST(self) -> None:
            received.append(self.rfile.read(int(self.headers["Content-Length"])))
            self._send(*answers.pop(0))

        def log_message(self, *args: object) -> None:
            return  # the stub's access log isn't the test's output

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}/", received, answers
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


def test_the_connection_reads_props_and_answers_errors_as_their_status(stub: Stub) -> None:
    url, received, answers = stub
    conn = host.Connection(url, timeout_s=10.0)
    assert conn.props() == PROPS
    answers += [(200, b"{}"), (400, b'{"error": 1}')]
    assert conn.post(host.CHAT, b"{}") == (200, b"{}")
    assert conn.post(host.CHAT, b"[]") == (400, b'{"error": 1}')
    assert received == [b"{}", b"[]"]


# --- replay.py -------------------------------------------------------------------------------------------------------


def _recorded_answer(a: Mapping[str, Any]) -> tuple[int, bytes]:
    usage = {"prompt_tokens": a["prompt_tokens"], "completion_tokens": a["completion_tokens"]}
    return 200, _answer({"content": a["raw"], "reasoning_content": None}, finish=a["finish"], usage=usage)


def _recorded(rows: list[dict[str, Any]]) -> list[tuple[int, bytes]]:
    return [_recorded_answer(a) for s in rows for a in s["attempts"]]


def test_the_replay_of_a_dev_run_with_its_recorded_replies_is_identical(
    stub: Stub, capsys: pytest.CaptureFixture[str]
) -> None:
    url, received, answers = stub
    answers += _recorded(ROWS[1:])
    assert replay.main(["--endpoint", url, "--run", str(RUN)]) == 0
    assert "20 samples" in capsys.readouterr().out
    assert not answers
    assert len(received) == sum(len(s["attempts"]) for s in ROWS[1:]) == 74


def test_a_changed_reply_is_a_mismatch_named_by_its_field(stub: Stub) -> None:
    url, _, answers = stub
    sample = ROWS[1]
    answers += _recorded([sample])
    status, raw = answers[0]
    answers[0] = (status, raw.replace(b'"completion_tokens": ', b'"completion_tokens": 1'))
    last = dict(sample["attempts"][-1], raw=sample["attempts"][-1]["raw"] + " ")  # parses the same: only raw moves
    answers[-1] = _recorded_answer(last)
    s = replay.setting(ROWS[0], ARMS_YAML)
    chat = replay.checked_chat(host.Connection(url).post, s, clock=fixed_clock(*range(99)))
    assert [(m.attempt, m.field) for m in replay.replay([sample], chat, s)] == [
        (0, "completion_tokens"),
        (len(sample["attempts"]) - 1, "raw"),
    ]


def test_a_different_number_of_attempts_is_a_mismatch() -> None:
    attempts = ROWS[1]["attempts"]
    n = len(attempts)
    assert replay.compare("p", attempts, attempts[:-1]) == [replay.Mismatch("p", n - 1, "attempts", n, n - 1)]


def test_the_check_stops_when_the_new_body_is_not_the_loop_s() -> None:
    s = replay.setting(ROWS[0], ARMS_YAML)
    chat = replay.checked_chat(lambda p, d: (200, b""), s, clock=fixed_clock(0.0, 0.0))
    built = loop.request_body(ARMS_YAML, MESSAGES, 1, None)
    with pytest.raises(replay.ReplayRefused, match="another request"):
        chat({**built, "seed": 1, "max_tokens": 1})


def _head(**over: object) -> dict[str, Any]:
    head = copy.deepcopy(ROWS[0])
    for path, value in over.items():
        node = head
        *parents, leaf = path.split("__")
        for p in parents:
            node = node[p]
        node[leaf] = value
    return head


@pytest.mark.parametrize(
    ("head", "match"),
    [
        (_head(kind="sample"), "isn't a specgen1b-run header"),
        (_head(run__split="test"), "never a test run"),
        (_head(engine__server_flags="-c 1"), "isn't engine-1's"),
        (_head(arm="C2"), "isn't a local stage 1b B arm"),
        (_head(model__id="X"), "isn't one arms.yaml freezes"),
        (_head(model__file="other.gguf"), "isn't one arms.yaml freezes"),
        (_head(pack__number=9), "isn't in stage 1b's packs"),
        (_head(pack__sha256="0" * 64), "isn't the pack the run used"),
    ],
)
def test_a_run_that_is_not_a_dev_b_run_at_engine_1_is_refused(head: dict[str, Any], match: str) -> None:
    with pytest.raises(replay.ReplayRefused, match=match):
        replay.setting(head, ARMS_YAML)


def test_a_prompt_outside_the_tuning_pool_is_refused() -> None:
    s = replay.setting(ROWS[0], ARMS_YAML)
    sample = copy.deepcopy(ROWS[1])
    sample["key"]["prompt_id"] = "zz99"
    with pytest.raises(replay.ReplayRefused, match="zz99"):
        replay.replay([sample], lambda body: (generate.Reply("", "stop", 0, None, None), None), s)


def test_main_refuses_a_run_it_cannot_replay(stub: Stub, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    run = tmp_path / "run.jsonl"
    run.write_text(json.dumps(_head(run__split="test")) + "\n")
    assert replay.main(["--endpoint", stub[0], "--run", str(run)]) == 2
    assert stub[1] == []  # refused before any request
    assert "never a test run" in capsys.readouterr().err


def test_main_reports_mismatches_and_fails(stub: Stub, capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    url, _, answers = stub
    run = tmp_path / "run.jsonl"
    run.write_text("".join(json.dumps(r) + "\n" for r in ROWS[:2]))
    answers += [
        (s, b.replace(b'"finish_reason": "stop"', b'"finish_reason": "length"')) for s, b in _recorded(ROWS[1:2])
    ]
    assert replay.main(["--endpoint", url, "--run", str(run)]) == 1
    out = capsys.readouterr().out
    assert "finish was 'stop', now 'length'" in out
    assert "the build stops" in out
