"""Step 2's harness (plan step 2): engine configurations, the request body, one call's record, the host's connection
and clock, and the replay check, run end to end against a stub server on a localhost port 0 that answers with a
stage 1b dev run's recorded replies. No test calls a model."""

from __future__ import annotations

import copy
import dataclasses
import errno
import json
import socket
import ssl
import struct
import threading
import types
import urllib.request
from collections.abc import Iterator, Mapping
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

import generate
import protocol
import pytest
from specgen1b import feedback, loop
from specgen1b.arms import B_ARMS
from specgen1b.strict import FileRefused, read_jsonl
from specgen1c import calls, host, records, replay, request, seeds
from specgen1c.chat import NotTheLoopsRequest, loop_chat
from specgen1c.engine import ServerRefused, check_server, engine, load_engines, read_engines

from simcore.core.digest import digest

ARMS_YAML: dict[str, Any] = protocol.load_arms()
RUN = Path(replay.PACKS_1B).parent / "runs" / "k04" / "p04-tuning-k04-S-B3.jsonl"
ROWS = read_jsonl(RUN)
MESSAGES = [{"role": "system", "content": "s"}, {"role": "user", "content": "u"}]
E1 = engine("engine-1")
# The stub server's URL, the requests it received, the answers it gives in turn, and the /props it answers
FAULT = 0  # a status the stub reads as "break this answer", its body naming how
FAULTS = ["silent", "garbage", "short", "reset"]
Stub = tuple[str, list[bytes], list[tuple[int, bytes]], dict[str, Any]]
FAST_S = 10.0  # a stub that stops answering fails the test in seconds, not the client's 30-minute default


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


def test_an_engine_s_digest_is_its_configuration_not_its_note() -> None:
    renamed = dataclasses.replace(E1, what="another note")
    assert renamed.digest() == E1.digest()  # review A-6
    assert dataclasses.replace(E1, n_ctx=8192).digest() != E1.digest()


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
    dec = request.decoding(ARMS_YAML, thinking=False)
    ours = request.body(messages=MESSAGES, seed=7, engine=E1, decoding=dec, schema=schema)
    assert json.dumps(ours) == json.dumps(loop.request_body(ARMS_YAML, MESSAGES, 7, schema))


def test_thinking_on_is_asked_for_and_named_in_the_decoding_a_pipeline_holds() -> None:
    on, off = request.decoding(ARMS_YAML, thinking=True), request.decoding(ARMS_YAML, thinking=False)
    ours = request.body(messages=MESSAGES, seed=7, engine=engine("engine-2"), decoding=on, schema=None)
    assert ours["chat_template_kwargs"] == {"enable_thinking": True}
    assert ours["max_tokens"] == 20480
    assert digest(on) != digest(off)  # review A-2: two pipelines, never one sample key


@pytest.mark.parametrize(
    "dec",
    [
        {k: v for k, v in request.decoding(ARMS_YAML, thinking=False).items() if k != "thinking"},
        {**request.decoding(ARMS_YAML, thinking=False), "thinking": "off"},
        {**request.decoding(ARMS_YAML, thinking=False), "seed": 1},
    ],
)
def test_a_decoding_without_thinking_named_true_or_false_is_refused(dec: dict[str, Any]) -> None:
    with pytest.raises(ValueError, match="thinking true or false"):
        request.body(messages=MESSAGES, seed=7, engine=E1, decoding=dec, schema=None)


# --- calls.py --------------------------------------------------------------------------------------------------------


def _answer(message: Mapping[str, Any], finish: object = "stop", usage: object = None) -> bytes:
    usage = {"prompt_tokens": 12, "completion_tokens": 5} if usage is None else usage
    return json.dumps({"choices": [{"message": dict(message), "finish_reason": finish}], "usage": usage}).encode()


def test_a_reply_and_its_thinking_are_kept_apart_and_recorded() -> None:
    raw = _answer({"content": '{"a":1}', "reasoning_content": "first, the legs"})
    c = calls.from_answer(200, raw, messages=MESSAGES, seed=seeds.call_seed(0, "geometry"), wall_s=1.23456)
    assert (c.content, c.reasoning, c.reasoning_chars, c.finish) == ('{"a":1}', "first, the legs", 15, "stop")
    assert c.reply() == generate.Reply('{"a":1}', "stop", 15, 12, 5)
    rec = c.record(role="geometry", round_=None, attempt=0)
    assert rec["seed"] == c.seed == seeds.call_seed(0, "geometry")
    assert set(rec) == records.CALL_KEYS
    assert rec["wall_s"] == 1.235
    assert rec["reasoning"] == "first, the legs"
    assert rec["messages_digest"] == digest(MESSAGES)
    records.check_call(rec, 0, "call")  # the record the run reader takes


def test_a_reply_without_content_or_usage_reads_as_empty_and_unknown() -> None:
    raw = json.dumps({"choices": [{"message": {}}], "usage": None}).encode()
    c = calls.from_answer(200, raw, messages=MESSAGES, seed=0, wall_s=None)
    assert (c.content, c.reasoning, c.finish, c.prompt_tokens, c.wall_s) == ("", None, None, None, None)
    c = calls.from_answer(200, b'{"choices": [{"message": {"content": null}}]}', messages=MESSAGES, seed=0, wall_s=0.0)
    assert c.content == ""
    assert c.record(role="list", round_=None, attempt=0)["wall_s"] == 0.0


def test_a_context_overflow_is_an_empty_call_that_says_so() -> None:
    raw = json.dumps({"error": {"type": calls.OVERFLOW_TYPE, "message": "too long"}}).encode()
    c = calls.from_answer(400, raw, messages=MESSAGES, seed=0, wall_s=0.5)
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
        (200, b'{"choices": [{"message": "hi"}]}', "no message"),  # review F2: refused, not read as empty
        (200, b'{"choices": [{"message": null}]}', "no message"),
        (200, b'{"choices": [{}]}', "no message"),
        (200, _answer({"content": "x"}, usage="none"), "usage that isn't a mapping"),
        (200, _answer({"content": "x"}, usage=0), "usage that isn't a mapping"),  # delta N-2: falsy isn't absent
        (200, _answer({"content": "x"}, usage=[]), "usage that isn't a mapping"),
        (400, b"[" * 100_000 + b"]" * 100_000, "answered 400"),
        (200, _answer({"content": 3}), "int, not text"),
        (200, _answer({"content": "x"}, usage={"prompt_tokens": -1}), "not a whole number"),
        (200, _answer({"content": "x"}, usage={"completion_tokens": True}), "not a whole number"),
    ],
)
def test_an_answer_that_is_not_a_reply_fails_the_call(status: int, raw: bytes, match: str) -> None:
    with pytest.raises(calls.CallFailed, match=match):
        calls.from_answer(status, raw, messages=MESSAGES, seed=0, wall_s=0.1)


def _too_deep(_raw: object) -> object:
    """The parser at its stack's end. The depth that reaches it is the interpreter's: 100,000 levels on 3.12, past
    10,000,000 on 3.14, so the test raises it and doesn't count on one (CI on 3.14, 2026-12-12)."""
    raise RecursionError("maximum recursion depth exceeded")


def _deep_json() -> types.SimpleNamespace:
    """``calls``' own ``json``, its parser at the stack's end: only the reply reader sees it, not the run's reader."""
    return types.SimpleNamespace(loads=_too_deep, JSONDecodeError=json.JSONDecodeError)


def test_an_answer_nested_past_the_stack_fails_the_call(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(calls, "json", _deep_json())
    with pytest.raises(calls.CallFailed, match="isn't JSON"):
        calls.from_answer(200, b"[[[]]]", messages=MESSAGES, seed=0, wall_s=0.1)


@pytest.mark.parametrize("wall_s", [-0.1, float("nan"), float("inf")])
def test_a_wall_time_is_a_finite_time_of_at_least_zero(wall_s: float) -> None:
    with pytest.raises(ValueError, match="wall_s"):
        calls.from_answer(200, _answer({"content": "x"}), messages=MESSAGES, seed=0, wall_s=wall_s)


# --- host.py ---------------------------------------------------------------------------------------------------------


def test_a_call_sends_the_body_as_stage_1_does_and_times_it_on_the_clock_it_is_given() -> None:
    sent: list[tuple[str, bytes]] = []

    def post(path: str, data: bytes) -> tuple[int, bytes]:
        sent.append((path, data))
        return 200, _answer({"content": "ok"})

    body = {"messages": MESSAGES, "seed": 1}
    c = host.call(post, body, clock=fixed_clock(10.0, 12.5))
    assert sent == [("/v1/chat/completions", json.dumps(body).encode("utf-8"))]
    assert (c.content, c.wall_s, c.seed) == ("ok", 2.5, 1)


def test_no_test_reaches_the_real_clock() -> None:
    with pytest.raises(AssertionError, match="real clock"):
        host.wall_clock()


def _break(handler: BaseHTTPRequestHandler, kind: str) -> None:
    """Answer a POST the broken way ``kind`` names (FAULTS), then close the connection."""
    handler.close_connection = True
    if kind == "garbage":
        handler.wfile.write(b"not a status line\r\n\r\n")
    elif kind == "short":
        handler.wfile.write(b'HTTP/1.1 200 OK\r\nContent-Length: 100\r\n\r\n{"ch')
    elif kind == "reset":  # a zero linger turns the close into a reset
        handler.connection.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
    # "silent": nothing is written, and the connection closes


@pytest.fixture
def stub() -> Iterator[Stub]:
    """A llama-server stand-in on 127.0.0.1, port 0: ``/props`` is ``props`` (PROPS, or raw bytes under ``"raw"``),
    and each POST is answered by the next of ``answers`` (status, body), its request kept in ``received``. A status
    of FAULT breaks the answer the way its body names (FAULTS)."""
    received: list[bytes] = []
    answers: list[tuple[int, bytes]] = []
    props: dict[str, Any] = dict(PROPS)

    class Handler(BaseHTTPRequestHandler):
        def _send(self, status: int, data: bytes) -> None:
            self.send_response(status)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self) -> None:
            self._send(200, props["raw"] if "raw" in props else json.dumps(props).encode())

        def do_POST(self) -> None:
            received.append(self.rfile.read(int(self.headers["Content-Length"])))
            status, data = answers.pop(0)
            if status == FAULT:
                _break(self, data.decode())
            else:
                self._send(status, data)

        def log_message(self, *args: object) -> None:
            return  # the stub's access log isn't the test's output

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}/", received, answers, props
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


def test_the_connection_ignores_a_proxy_in_the_environment(stub: Stub, monkeypatch: pytest.MonkeyPatch) -> None:
    dead = ThreadingHTTPServer(("127.0.0.1", 0), BaseHTTPRequestHandler)
    dead.server_close()  # a proxy that refuses every connection: reaching it would fail the call
    for name in ("HTTP_PROXY", "http_proxy"):
        monkeypatch.setenv(name, f"http://127.0.0.1:{dead.server_address[1]}")
    monkeypatch.delenv("NO_PROXY", raising=False)
    monkeypatch.delenv("no_proxy", raising=False)
    assert host.Connection(stub[0], timeout_s=FAST_S).props() == PROPS


def test_the_connection_reads_props_and_answers_errors_as_their_status(stub: Stub) -> None:
    url, received, answers, _ = stub
    conn = host.Connection(url, timeout_s=FAST_S)
    assert conn.props() == PROPS
    answers += [(200, b"{}"), (400, b'{"error": 1}')]
    assert conn.post(host.CHAT, b"{}") == (200, b"{}")
    assert conn.post(host.CHAT, b"[]") == (400, b'{"error": 1}')
    assert received == [b"{}", b"[]"]


# --- replay.py -------------------------------------------------------------------------------------------------------

HEAD = ROWS[0]
WEIGHTS = HEAD["model"]["weights_sha256"]
SAMPLE = ROWS[1]  # four attempts, the most the loop makes: a change to the last can't start another
LAST = len(SAMPLE["attempts"]) - 1


def _recorded_answer(a: Mapping[str, Any], reasoning: str | None = None) -> tuple[int, bytes]:
    usage = {"prompt_tokens": a["prompt_tokens"], "completion_tokens": a["completion_tokens"]}
    return 200, _answer({"content": a["raw"], "reasoning_content": reasoning}, finish=a["finish"], usage=usage)


def _recorded(rows: list[dict[str, Any]]) -> list[tuple[int, bytes]]:
    return [_recorded_answer(a) for s in rows for a in s["attempts"]]


def counting_clock() -> host.Clock:
    ticks = iter(range(1_000_000))
    return lambda: float(next(ticks))


def _main(url: str, run: Path = RUN, *extra: str) -> int:
    argv = ["--endpoint", url, "--weights-sha256", WEIGHTS, "--run", str(run), "--timeout-s", str(FAST_S), *extra]
    return replay.main(argv, clock=counting_clock())


def test_the_replay_of_a_dev_run_with_its_recorded_replies_is_identical(
    stub: Stub, capsys: pytest.CaptureFixture[str]
) -> None:
    url, received, answers, _ = stub
    answers += _recorded(ROWS[1:])
    assert _main(url) == 0
    assert (
        "20 samples of p04-tuning-k04-S-B3.jsonl at engine-1 (b10621-c1d0e7a00): identical" in capsys.readouterr().out
    )
    assert not answers
    sent = [json.loads(r)["seed"] for r in received]
    assert sent == [a["seed"] for s in ROWS[1:] for a in s["attempts"]]  # review D-3: the run's seeds, call for call
    assert len(sent) == 74


def _replayed(url: str, sample: Mapping[str, Any] = SAMPLE) -> list[replay.Mismatch]:
    s = replay.setting(HEAD, ARMS_YAML)
    return replay.replay([sample], host.Connection(url, timeout_s=FAST_S).post, s, clock=counting_clock())


@pytest.mark.parametrize(
    ("change", "field"),
    [
        ({"raw": SAMPLE["attempts"][LAST]["raw"] + " "}, "raw"),  # parses the same: only raw moves
        ({"finish": "length"}, "finish"),
        ({"prompt_tokens": 1}, "prompt_tokens"),
        ({"completion_tokens": 1}, "completion_tokens"),
    ],
)
def test_each_server_field_that_moves_is_a_mismatch_named_by_it(stub: Stub, change: dict[str, Any], field: str) -> None:
    url, _, answers, _ = stub
    answers += _recorded([SAMPLE])
    answers[LAST] = _recorded_answer({**SAMPLE["attempts"][LAST], **change})
    found = _replayed(url)
    assert (LAST, field, "the server or the client") in {(m.attempt, m.field, m.source) for m in found}


def test_thinking_where_none_was_recorded_is_a_mismatch(stub: Stub) -> None:
    url, _, answers, _ = stub
    answers += _recorded([SAMPLE])
    answers[LAST] = _recorded_answer(SAMPLE["attempts"][LAST], reasoning="hmm")
    assert [(m.attempt, m.field) for m in _replayed(url)] == [(LAST, "reasoning_chars")]


def test_a_changed_seed_rule_is_named_as_stage_1b_s_drift(stub: Stub, monkeypatch: pytest.MonkeyPatch) -> None:
    url, _, answers, _ = stub
    answers += _recorded([SAMPLE])
    rule = protocol.retry_seed
    monkeypatch.setattr(protocol, "retry_seed", lambda attempt, seed: rule(attempt, seed) + 1)
    found = _replayed(url)
    assert {(m.field, m.source) for m in found} == {("seed", "stage 1b's loop")}


def test_a_changed_feedback_sentence_is_named_as_stage_1b_s_drift(stub: Stub, monkeypatch: pytest.MonkeyPatch) -> None:
    url, _, answers, _ = stub
    answers += _recorded([SAMPLE])
    message = feedback.message
    monkeypatch.setattr(feedback, "message", lambda faults: message(faults) + " ")
    assert {m.field for m in _replayed(url)} == {"fed_back"}


# What the replay must compare, written out here and not read from replay.py, so a field dropped there is a red test
SERVER_FIELDS = [
    "raw",
    "finish",
    "context_overflow",
    "reasoning_chars",
    "prompt_tokens",
    "completion_tokens",
]
LOOP_FIELDS = ["seed", "klass", "verdict", "m1_pass", "passes", "faults", "step5_ran", "diagnostics", "fed_back"]


def test_the_replay_compares_every_field_a_recorded_attempt_holds_but_its_index_and_wall_time() -> None:
    recorded = set(SAMPLE["attempts"][0]) - {"attempt", "wall_s"}
    assert recorded == set(SERVER_FIELDS) | set(LOOP_FIELDS)
    assert (set(replay.SERVER_FIELDS), set(replay.LOOP_FIELDS)) == (set(SERVER_FIELDS), set(LOOP_FIELDS))


@pytest.mark.parametrize("field", [*SERVER_FIELDS, *LOOP_FIELDS])
def test_compare_names_each_field_it_holds(field: str) -> None:  # delta Exec SF-A: drop one and this goes red
    attempts = SAMPLE["attempts"]
    moved = [*attempts[:-1], {**attempts[-1], field: "moved"}]
    found = replay.compare("p", attempts, moved)
    assert [(m.attempt, m.field) for m in found] == [(LAST, field)]
    assert found[0].source == ("stage 1b's loop" if field in LOOP_FIELDS else "the server or the client")


def test_compare_names_the_loop_s_drift_before_the_reply_it_moved() -> None:  # delta 2, W2-1 and W-7
    attempts = SAMPLE["attempts"]
    moved = [*attempts[:-1], {**attempts[-1], "seed": -1, "raw": "another reply"}]
    assert [m.field for m in replay.compare("p", attempts, moved)] == ["seed", "raw"]


def test_compare_names_the_server_s_drift_before_what_the_loop_made_of_it() -> None:  # delta 3, D3-1
    attempts = SAMPLE["attempts"]
    moved = [*attempts[:-1], {**attempts[-1], "raw": "another reply", "klass": "moved", "faults": ["moved"]}]
    assert [m.field for m in replay.compare("p", attempts, moved)] == ["raw", "klass", "faults"]


def test_compare_names_a_different_number_of_attempts_and_an_overflow() -> None:
    attempts = SAMPLE["attempts"]
    n = len(attempts)
    assert replay.compare("p", attempts, attempts[:-1]) == [replay.Mismatch("p", n - 1, "attempts", n, n - 1)]
    moved = [*attempts[:-1], {**attempts[-1], "context_overflow": True}]
    assert [m.field for m in replay.compare("p", attempts, moved)] == ["context_overflow"]


def _posting(sent: list[bytes], answer: bytes) -> host.Post:
    def post(path: str, data: bytes) -> tuple[int, bytes]:
        sent.append(data)
        return 200, answer

    return post


def test_the_check_stops_before_sending_a_body_that_is_not_the_loop_s() -> None:
    sent: list[bytes] = []
    kept: list[calls.Call] = []
    chat = loop_chat(
        _posting(sent, b""), clock=fixed_clock(0.0, 0.0), engine=engine("engine-2"),
        decoding=request.decoding(ARMS_YAML, thinking=False), schema=None, kept=kept, same_as_loop=True,
    )  # fmt: skip
    with pytest.raises(NotTheLoopsRequest):
        chat(loop.request_body(ARMS_YAML, MESSAGES, 1, None))
    assert sent == []


def test_main_stops_before_sending_a_request_that_is_not_the_loop_s(
    stub: Stub, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:  # delta Exec SF-B: the byte check on the shipped path
    url, received, _, _ = stub
    body = request.body
    monkeypatch.setattr(request, "body", lambda **kw: {**body(**kw), "max_tokens": 1})
    assert _main(url) == 2
    assert "another request" in capsys.readouterr().err
    assert received == []


@pytest.mark.parametrize("with_schema", [True, False])
def test_a_chat_and_a_loop_that_disagree_on_the_schema_are_refused_in_every_mode(with_schema: bool) -> None:
    sent: list[bytes] = []
    chat = loop_chat(
        _posting(sent, b""), clock=fixed_clock(0.0, 0.0), engine=E1,
        decoding=request.decoding(ARMS_YAML, thinking=False), schema={"type": "object"} if with_schema else None,
        kept=[],
    )  # fmt: skip
    with pytest.raises(NotTheLoopsRequest, match="whether the server decodes under a schema"):  # delta W-3
        chat(loop.request_body(ARMS_YAML, MESSAGES, 1, None if with_schema else {"type": "object"}))
    assert sent == []


def test_the_byte_check_compares_the_arm_s_schema_too() -> None:
    sent: list[bytes] = []
    chat = loop_chat(
        _posting(sent, b""), clock=fixed_clock(0.0, 0.0), engine=E1,
        decoding=request.decoding(ARMS_YAML, thinking=False), schema={"type": "object"}, kept=[], same_as_loop=True,
    )  # fmt: skip
    with pytest.raises(NotTheLoopsRequest):  # review N4: the schema is the arm's, not read back from the loop's body
        chat(loop.request_body(ARMS_YAML, MESSAGES, 1, {"type": "array"}))
    assert sent == []


def test_the_loop_chat_keeps_every_call_whole_with_stage_1c_s_request() -> None:
    sent: list[bytes] = []
    kept: list[calls.Call] = []
    answer = _answer({"content": "{}", "reasoning_content": "first, the legs"})
    chat = loop_chat(
        _posting(sent, answer), clock=fixed_clock(1.0, 3.0), engine=engine("engine-2"),
        decoding=request.decoding(ARMS_YAML, thinking=True), schema=None, kept=kept,
    )  # fmt: skip
    reply, wall_s = chat(loop.request_body(ARMS_YAML, MESSAGES, 1, None))
    assert (reply.reasoning_chars, wall_s) == (15, 2.0)
    assert [c.reasoning for c in kept] == ["first, the legs"]
    assert json.loads(sent[0])["max_tokens"] == 20480
    assert json.loads(sent[0])["chat_template_kwargs"] == {"enable_thinking": True}


def _head(**over: object) -> dict[str, Any]:
    head = copy.deepcopy(HEAD)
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
        (_head(run__split="test"), "a local B arm's dev run"),
        (_head(arm="C2"), "a local B arm's dev run"),
        (_head(engine__server_flags="-c 1"), "isn't engine-1's"),
        (_head(decoding__thinking=True), "decoding isn't engine-1's"),
        (_head(decoding__max_output_tokens=2048), "decoding isn't engine-1's"),
        (_head(decoding__temperature=0.6), "decoding isn't engine-1's"),
        (_head(decoding__retries=2), "retry rule isn't today's"),  # delta 3, D3-3
        (_head(decoding__retry_seed="attempt + seed"), "retry rule isn't today's"),
        (_head(model__id="X"), "isn't one arms.yaml freezes"),
        (_head(model__file="other.gguf"), "isn't one arms.yaml freezes"),
        (_head(pack__number=9), "isn't in stage 1b's packs"),
        (_head(pack__sha256="0" * 64), "isn't the pack the run used"),
        (_head(prompts__sha256="0" * 64), "aren't today's dev prompts"),  # delta D SF-1
        (_head(schema_digest="sha256/c14n-1:" + "0" * 64), "isn't the one the run sent"),
        (_head(decoding=[1]), "decoding is list, not dict"),  # delta W-1: refused, not a crash
        (_head(pack__number="4"), "pack.number is str, not int"),
        (_head(pack__number=True), "pack.number is bool, not int"),
        (_head(model="S"), "has no model.id"),
        (_head(arm=None), "arm is NoneType"),
    ],
)
def test_a_run_that_is_not_a_dev_b_run_at_engine_1_is_refused(head: dict[str, Any], match: str) -> None:
    with pytest.raises(replay.ReplayRefused, match=match):
        replay.setting(head, ARMS_YAML)


def test_a_prompt_outside_the_tuning_pool_is_refused(stub: Stub) -> None:
    sample = copy.deepcopy(SAMPLE)
    sample["key"]["prompt_id"] = "zz99"
    with pytest.raises(replay.ReplayRefused, match="zz99"):
        _replayed(stub[0], sample)


def _run_file(tmp_path: Path, head: Mapping[str, Any], *samples: Mapping[str, Any]) -> Path:
    run = tmp_path / "run.jsonl"
    run.write_text("".join(json.dumps(r) + "\n" for r in (head, *samples)))
    return run


@pytest.mark.parametrize(
    ("props", "match"),
    [
        ({"total_slots": 2}, "2 slots"),  # review Executor SF-1: the server check runs on the shipped path
        ({"build_info": "b1-x"}, "is build"),
        ({"raw": b"[1]"}, "not a mapping"),
    ],
)
def test_main_refuses_a_server_that_is_not_engine_1_before_any_request(
    stub: Stub, capsys: pytest.CaptureFixture[str], props: dict[str, Any], match: str
) -> None:
    url, received, _, served = stub
    served.update(props)
    assert _main(url) == 2
    assert match in capsys.readouterr().err
    assert received == []


def test_main_refuses_a_run_or_weights_it_cannot_replay(
    stub: Stub, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    url, received, _, _ = stub
    assert _main(url, _run_file(tmp_path, _head(engine__server_flags="-c 1"), SAMPLE)) == 2
    assert "isn't engine-1's" in capsys.readouterr().err
    assert _main(url, _run_file(tmp_path, {"kind": "header"}, SAMPLE)) == 2  # stage 1b's reader refuses it
    capsys.readouterr()
    argv = ["--endpoint", url, "--weights-sha256", "0" * 64, "--run", str(RUN)]
    assert replay.main(argv, clock=counting_clock()) == 2
    assert "measured weights" in capsys.readouterr().err
    assert received == []


def test_main_refuses_a_header_missing_a_field_it_reads(
    stub: Stub, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    head = copy.deepcopy(HEAD)
    del head["model"]["weights_sha256"]
    assert _main(stub[0], _run_file(tmp_path, head, SAMPLE)) == 2
    assert "weights_sha256" in capsys.readouterr().err
    assert _main(stub[0], tmp_path / "absent.jsonl") == 2
    assert "no run file" in capsys.readouterr().err


def test_the_measured_weights_may_be_written_as_shasum_prints_them(stub: Stub, tmp_path: Path) -> None:
    url, _, answers, _ = stub
    answers += _recorded([SAMPLE])
    argv = [
        "--endpoint",
        url,
        "--weights-sha256",
        f"  {WEIGHTS.upper()} \n",
        "--run",
        str(_run_file(tmp_path, HEAD, SAMPLE)),
    ]
    assert replay.main([*argv, "--timeout-s", str(FAST_S)], clock=counting_clock()) == 0


@pytest.mark.parametrize("props", [b"\xff", "too deep", b"not json"])
def test_main_says_a_props_that_is_not_json_is_the_server_failing(
    stub: Stub, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch, props: bytes | str
) -> None:  # delta W-2
    if props == "too deep":
        monkeypatch.setattr(calls, "json", _deep_json())
        props = b"[[[]]]"
    stub[3]["raw"] = props
    assert _main(stub[0]) == 3
    assert "the server failed" in capsys.readouterr().err


def test_main_says_when_the_server_fails_apart_from_a_mismatch(
    stub: Stub, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    url, _, answers, _served = stub
    run = _run_file(tmp_path, HEAD, SAMPLE)
    answers.append((500, b"oops"))
    assert _main(url, run) == 3
    assert "the server failed: the server answered 500" in capsys.readouterr().err
    dead = ThreadingHTTPServer(("127.0.0.1", 0), BaseHTTPRequestHandler)
    dead.server_close()  # its port is closed: a connection is refused
    assert _main(f"http://127.0.0.1:{dead.server_address[1]}/", run) == 3
    assert "the server failed" in capsys.readouterr().err


@pytest.mark.parametrize("kind", FAULTS)
def test_main_says_a_broken_answer_is_the_server_failing(
    stub: Stub, tmp_path: Path, capsys: pytest.CaptureFixture[str], kind: str
) -> None:  # delta 2, Exec SF-2: a hang-up, a bad status line, a short body and a reset all exit 3
    url, _, answers, _ = stub
    answers.append((FAULT, kind.encode()))
    assert _main(url, _run_file(tmp_path, HEAD, SAMPLE)) == 3
    assert "the server failed" in capsys.readouterr().err


@pytest.mark.parametrize(
    "error",
    [
        OSError(errno.EHOSTUNREACH, "No route to host"),  # a tailnet drop mid-call (delta 3, D3-2)
        TimeoutError("timed out"),  # --timeout-s spent, raised here, not waited for (delta 3, Exec on SF-2)
        ConnectionResetError(errno.ECONNRESET, "reset"),  # held apart from the stub's reset (delta 3, NIT-B)
        ssl.SSLError("bad record"),  # an https endpoint's fault
    ],
)
def test_main_says_a_fault_under_the_connection_is_the_server_failing(
    stub: Stub, tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch, error: OSError
) -> None:  # raised beneath host.Connection, in urllib's opener, so the connection's own handling is what's tested
    real = urllib.request.OpenerDirector.open

    def fail_on_post(self: urllib.request.OpenerDirector, req: Any, *args: Any, **kwargs: Any) -> Any:
        if isinstance(req, urllib.request.Request) and req.data is not None:
            raise error
        return real(self, req, *args, **kwargs)

    monkeypatch.setattr(urllib.request.OpenerDirector, "open", fail_on_post)
    assert _main(stub[0], _run_file(tmp_path, HEAD, SAMPLE)) == 3
    assert f"the server failed: {type(error).__name__}" in capsys.readouterr().err


@pytest.mark.parametrize("timeout", ["0", "-1", "nan", "inf"])
def test_main_refuses_a_timeout_that_is_not_a_positive_number_of_seconds(
    stub: Stub, capsys: pytest.CaptureFixture[str], timeout: str
) -> None:  # delta 4, NIT 4: the operator's, refused (exit 2), not the server failing
    argv = ["--endpoint", stub[0], "--weights-sha256", WEIGHTS, "--run", str(RUN), "--timeout-s", timeout]
    assert replay.main(argv, clock=counting_clock()) == 2
    assert "--timeout-s is a finite number" in capsys.readouterr().err
    assert stub[1] == []


def test_every_committed_b_arm_dev_run_is_one_the_replay_accepts() -> None:  # delta 4, NIT 3
    heads = []
    for run in sorted((Path(replay.PACKS_1B).parent / "runs").glob("k*/*.jsonl")):
        with run.open(encoding="utf-8") as f:
            heads.append(json.loads(f.readline()))
    b_runs = [h for h in heads if h.get("arm") in B_ARMS]
    assert len(b_runs) == 28
    for head in b_runs:
        replay.setting(head, ARMS_YAML)


@pytest.mark.parametrize("endpoint", ["foo", "ftp://127.0.0.1/", "http:///x", "http://127.0.0.1:notaport/"])
def test_main_refuses_an_endpoint_that_is_not_a_url_and_sends_nothing(
    stub: Stub, capsys: pytest.CaptureFixture[str], endpoint: str
) -> None:  # delta 2, Exec NIT-1: the operator's typo, not the server failing
    assert _main(endpoint) == 2
    assert "--endpoint is an http(s) URL" in capsys.readouterr().err
    assert stub[1] == []


def test_main_says_a_local_file_it_cannot_read_is_refused(
    stub: Stub, tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:  # delta 2, W2-2: an OSError that isn't the server's (here the split's hash) exits 2, nothing sent
    def unreadable(path: Path) -> str:
        raise PermissionError(f"cannot read {path.name}")

    monkeypatch.setattr(protocol, "sha256_file", unreadable)
    assert _main(stub[0], _run_file(tmp_path, HEAD, SAMPLE)) == 2
    assert "refused: a local file: cannot read" in capsys.readouterr().err
    assert stub[1] == []


def test_main_reports_mismatches_by_their_source_and_fails(
    stub: Stub, capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    url, _, answers, _ = stub
    answers += _recorded([SAMPLE])
    answers[LAST] = _recorded_answer({**SAMPLE["attempts"][LAST], "prompt_tokens": 1})
    assert _main(url, _run_file(tmp_path, HEAD, SAMPLE)) == 1
    out = capsys.readouterr().out
    assert "prompt_tokens (the server or the client):" in out
    assert "the build stops" in out
