"""The server end to end on a real localhost socket (port 0): handshake, refusals, states, and replay of its log."""

import io
import json
import select
import socket
import stat
import threading
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path

import pytest
from slice2_pacing import FAST_S
from slice2_server import WIRE_VERSION, config, npc
from slice2_server.__main__ import check_replay, main, serve, ticks_of
from slice2_server.intents import Say
from slice2_server.intents import parse as parse_intent
from slice2_server.metrics import log_meta, report, session_metrics
from slice2_server.server import Client, Server
from slice2_server.sim import Sim
from slice2_server.voice import Voice
from slice2_server.wire import FrameReader, encode

TOKEN = "t" * 32
META = json.dumps(log_meta(0.2, data=config.raw())) + "\n"


@contextmanager
def serving() -> Iterator[tuple[Server, io.StringIO]]:
    """A server at test pacing, ticking until the test is done with it (B47: no test waits on the real tick)."""
    log = io.StringIO()
    log.write(META)
    server = Server(Sim(config.load()), token=TOKEN, log=log, wall_tick_s=FAST_S)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    try:
        yield server, log
    finally:
        server.stop()
        thread.join(timeout=30)
        server.close()
    assert not thread.is_alive()


class FakeClock:
    """A clock that moves ``step`` seconds each time it is read, so a deadline passes without waiting for it."""

    def __init__(self, step: float) -> None:
        self.now, self.step = 0.0, step

    def __call__(self) -> float:
        self.now += self.step
        return self.now


def _read_to_close(sock: socket.socket) -> list[dict]:
    reader, got = FrameReader(), []
    sock.settimeout(10)  # a hang guard only: the server closes this socket before the test reads
    while data := sock.recv(65536):
        got += list(reader.feed(data))
    return got


def _read_until(sock: socket.socket, done: Callable[[list[dict]], bool]) -> list[dict]:
    """Read frames until ``done`` holds of what has arrived, or the server closes. A test waits on what it needs to
    see, never on a count of frames: a count let a free-running server fit five states before the reply a test was
    waiting for (2026-12-19)."""
    reader, got = FrameReader(), []
    sock.settimeout(10)  # a hang guard only
    while not done(got):
        data = sock.recv(65536)
        if not data:
            break
        got += list(reader.feed(data))
    return got


def _buffered_at_the_server(server: Server, sent: bytes) -> None:
    """Accept the waiting connection, then wait until every byte the client ``sent`` is in the server's socket,
    unread: the loop's first select then reads them all before its first tick. Loopback delivery is asynchronous
    (on macOS a review probe, 2026-12-19, found the bytes not yet readable just after ``sendall`` in about one
    connection in a hundred), so the test waits on the bytes themselves, never on a tick or a sleep. The accepted
    socket is non-blocking, so each peek follows a select; each select's 10 s is a hang guard only."""
    assert select.select([server._listener], [], [], 10)[0], "hang guard: the connection never reached the server"
    server._accept()
    assert server._client is not None
    conn = server._client.sock
    while True:
        assert select.select([conn], [], [], 10)[0], "hang guard: the frames never reached the server"
        buffered = conn.recv(len(sent), socket.MSG_PEEK)
        assert buffered, "the client closed before all its frames arrived"
        if len(buffered) == len(sent):
            return


def _hello(token: str = TOKEN) -> bytes:
    return encode({"type": "hello", "version": WIRE_VERSION, "token": token})


def test_a_session_handshakes_receives_states_and_replays(tmp_path: Path) -> None:
    # The server runs on this thread, and every frame the client sent is in its socket before the loop starts, so the
    # loop reads them all before its first tick: nothing but the server decides what happens between ticks. Once the
    # server ran free on its own thread and the frames went one by one; a loaded machine ran five ticks between them,
    # and the reply came after the test stopped reading (a mini gate run, 2026-12-19). The run is bounded and starts
    # without waiting for a hello, so a server that drops the client or never answers fails this test, never hangs it.
    log = io.StringIO()
    log.write(META)
    server = Server(Sim(config.load()), token=TOKEN, log=log, wall_tick_s=FAST_S)
    good = {"type": "move", "dir": [1, 0], "effort": 1, "overdrive": False}
    sent = _hello() + encode(good) + encode({"type": "move", "dir": "east"})
    with socket.create_connection(("127.0.0.1", server.port)) as sock:
        try:
            sock.sendall(sent)
            _buffered_at_the_server(server, sent)
            server.run(3)
        finally:
            server.close()  # once, whatever happened: it ends the log and closes the client's socket
        got = _read_to_close(sock)
    assert got[0]["type"] == "welcome"
    assert got[0]["shape"] == [60, 20, 24]
    assert got[0]["see_through"] == [3], "glass, which the client draws transparent (S2-8)"
    assert got[0]["room_box"] == [[2.0, 4.0, 0.4], [6.0, 7.0, 4.4]], "where the client draws the room behind the window"
    kinds = [(m["type"], m.get("code")) for m in got]
    assert ("error", "bad_intent") in kinds, "a bad intent gets a reply"
    assert [m["tick"] for m in got if m["type"] == "state"] == [1, 2, 3], "and the connection stays up"
    assert kinds.index(("error", "bad_intent")) < kinds.index(("state", None)), "at once, not after a tick"
    logged = [json.loads(line) for line in log.getvalue().splitlines()]
    assert [r["intents"] for r in logged if "intents" in r] == [[good]], "the good move reaches the world, alone"
    path = tmp_path / "session.jsonl"
    path.write_text(log.getvalue())
    assert check_replay(path)


@pytest.mark.parametrize(
    ("first", "code"),
    [
        (_hello("wrong"), "bad_hello"),
        (encode({"type": "move", "dir": [1, 0], "effort": 1, "overdrive": False}), "bad_hello"),
        (b"POST / HTTP/1.1\r\nOrigin: http://evil.example\r\n\r\n", "http_refused"),
    ],
)
def test_a_bad_first_frame_is_refused_and_closed(first: bytes, code: str) -> None:
    with serving() as (server, _), socket.create_connection(("127.0.0.1", server.port)) as sock:
        sock.sendall(first)
        got = _read_to_close(sock)
    assert [m["code"] for m in got] == [code]


def test_it_binds_only_to_localhost() -> None:
    with serving() as (server, _):
        assert server._listener.getsockname()[0] == "127.0.0.1"


def test_a_client_that_has_not_said_hello_is_sent_nothing() -> None:
    # Ticks run while this client stays silent; the server must not stream the world to an unauthenticated peer.
    # The client connects before the loop starts, so it is in from the first tick; the server closes it at the end.
    server = Server(Sim(config.load()), token=TOKEN, log=io.StringIO(), wall_tick_s=FAST_S)
    with socket.create_connection(("127.0.0.1", server.port)) as sock:
        server.run(ticks=3)
        assert server._client is not None, "a precondition: the silent client was in while the ticks ran"
        server.close()
        got = _read_to_close(sock)
    assert got == []


def test_stop_ends_the_loop_between_ticks_so_the_last_digest_replays(tmp_path: Path) -> None:
    # A Ctrl-C used to raise KeyboardInterrupt mid-tick, leaving half an advance in the final digest (a real session
    # failed replay that way). stop() only asks; the loop finishes its tick and returns.
    log = io.StringIO()
    log.write(META)
    server = Server(Sim(config.load()), token=TOKEN, log=log, wall_tick_s=FAST_S)
    thread = threading.Thread(target=server.run, daemon=True)  # no tick limit: only stop() ends it; daemon so a
    # missing stop fails the test instead of hanging pytest
    thread.start()
    with socket.create_connection(("127.0.0.1", server.port)) as sock:
        sock.sendall(_hello() + encode({"type": "move", "dir": [1, 0], "effort": 1, "overdrive": False}))
        # the world has ticked; the move went with the hello, so it rides their read (expected, not asserted: this
        # test is about the final digest)
        _read_until(sock, lambda got: any(m["type"] == "state" for m in got))
        server.stop()
        thread.join(timeout=30)
    assert not thread.is_alive()
    server.close()
    path = tmp_path / "session.jsonl"
    path.write_text(log.getvalue())
    assert check_replay(path)


def test_a_change_of_the_vendors_state_sends_a_line_and_logs_it(tmp_path: Path) -> None:
    cfg = config.load()
    log = io.StringIO()
    log.write(META)
    sim = Sim(cfg)
    sim.vendor_doing = npc.Doing("warn", "crate")  # staged: the vendor's first tick, back to idle, is a change of state
    server = Server(sim, token=TOKEN, log=log, voice=Voice(cfg.npc.voice, cfg.npc.canned, None), wall_tick_s=FAST_S)
    with socket.create_connection(("127.0.0.1", server.port)) as sock:
        sock.sendall(_hello() + encode({"type": "say", "text": "two bowls, please", "to": "vendor"}))
        server.run(30, start_after_auth=True)  # the first tick waits for the hello, so the line reaches this client
        server.close()
        got = _read_to_close(sock)
    lines = [m for m in got if m["type"] == "npc_line" and not m["reply"]]
    assert lines, "a line reached the client"
    assert lines[0]["source"] == "canned"
    assert lines[0]["text"] in cfg.npc.canned[lines[0]["state"]]
    assert '"line":' in log.getvalue(), "and the session log"
    path = tmp_path / "session.jsonl"
    path.write_text(log.getvalue())
    assert check_replay(path), "a session with words and lines in it still replays"


def test_the_server_runs_past_its_stats_report() -> None:
    # A stray line in _report once broke every session at tick 50, after every other test had stopped short of it.
    cfg = config.load()
    voice = Voice(cfg.npc.voice, cfg.npc.canned, None)
    server = Server(Sim(cfg), token=TOKEN, log=io.StringIO(), voice=voice, wall_tick_s=0.001)  # 55 ticks, fast
    try:
        server.run(ticks=55)
    finally:
        server.close()
    assert server.sim.tick == 55


def test_the_wall_pacing_never_changes_the_world() -> None:
    # wall_tick_s only says when the next tick runs; a tick is always the simulation's 0.1 s, so the digest agrees.
    digests = []
    for wall in (FAST_S, FAST_S / 10):
        server = Server(Sim(config.load()), token=TOKEN, log=io.StringIO(), wall_tick_s=wall)
        try:
            server.run(ticks=5)
        finally:
            server.close()
        digests.append(server.sim.digest())
    assert digests[0] == digests[1]


# --- review round (2026-11-21): reproductions written red-first --------------------------------------------------


def test_a_client_that_drops_mid_batch_does_not_crash_the_server() -> None:
    # Executor S2: the error reply's send failed and dropped the client, then the next frame in the same batch
    # asserted a client existed.
    server = Server(Sim(config.load()), token=TOKEN, log=io.StringIO(), wall_tick_s=FAST_S)
    a, b = socket.socketpair()
    a.setblocking(False)
    server._client = Client(a, 0.0)
    server._client.authed = True
    server._sel.register(a, 1)
    b.sendall(encode({"type": "bogus"}) + encode({"type": "bogus"}))
    b.close()  # the peer is gone, so the first error reply's send fails
    select.select([a], [], [], 5)
    server._read()  # must not raise
    assert server._client is None
    server.close()


def test_a_crash_mid_tick_leaves_a_log_that_replays_to_the_crash(tmp_path: Path) -> None:
    # Executor S1, second consequence: a crash logged an "end" digest of a half-applied tick, and replay dropped
    # the intents that caused it.

    log = io.StringIO()
    log.write(META)
    sim = Sim(config.load())
    server = Server(sim, token=TOKEN, log=log, wall_tick_s=FAST_S)
    real_step = sim.step

    def failing_step(intents):  # the third tick fails
        if sim.tick == 2:
            raise RuntimeError("boom")
        return real_step(intents)

    sim.step = failing_step  # type: ignore[method-assign]
    kindle = (parse_intent({"type": "kindle"}), {"type": "kindle"})
    server._pending.append(kindle)
    server._tick()  # tick 0, with an intent
    server._tick()  # tick 1
    server._pending.append(kindle)
    with pytest.raises(RuntimeError, match="boom"):
        server._tick()  # tick 2: its intent is logged, then the step fails
    server.close(clean=False)
    path = tmp_path / "s.jsonl"
    path.write_text(log.getvalue())
    assert '"end"' not in log.getvalue()
    assert '"crashed"' in log.getvalue()
    _, ticks, digest = ticks_of(path)
    assert digest is None
    assert len(ticks) == 3, "the crashing tick's intents are kept, so replay reaches the crash"


def test_lines_reach_only_an_authenticated_client() -> None:
    # Executor S7: the hello gate on vendor lines was held by the code alone.
    cfg = config.load()
    voice = Voice(cfg.npc.voice, cfg.npc.canned, None)
    sim = Sim(cfg)
    sim.vendor_doing = npc.Doing("warn", "crate")  # a change of state on the first tick, so a line is produced
    server = Server(sim, token=TOKEN, log=io.StringIO(), voice=voice, wall_tick_s=FAST_S)
    with socket.create_connection(("127.0.0.1", server.port)) as sock:
        server.run(6)  # the client is in from the first tick (it connected before the loop) and never says hello
        assert server._client is not None, "a precondition: the client was in while the line was made"
        server.close()
        got = _read_to_close(sock)
    assert got == [], "no hello, so no line and no state"


def test_serve_writes_the_run_file_the_log_and_an_end_that_replays(tmp_path: Path) -> None:
    # Executor S8: the shipped entry point never ran under a test.

    serve(0.2, 0, llm=False, root=tmp_path, ticks=3, wall_tick_s=FAST_S, start_after_auth=False)
    run = tmp_path / "run" / "session.json"
    assert stat.S_IMODE(run.stat().st_mode) == 0o600
    (log_path,) = (tmp_path / "sessions").iterdir()
    lines = log_path.read_text().splitlines()
    assert '"meta"' in lines[0]
    assert '"end"' in lines[-1]
    assert main(["replay", str(log_path)]) == 0
    serve(0.2, 0, llm=False, root=tmp_path, ticks=1, wall_tick_s=FAST_S, start_after_auth=False)
    assert len(list((tmp_path / "sessions").iterdir())) == 2, "a second launch never overwrites the first log"


def test_a_silent_connection_is_dropped_after_the_hello_deadline() -> None:
    # Executor N4 / Architecture N2: a local process that never says hello held the only client slot.
    # B47: the deadline passes on the server's own clock, which moves 0.01 s per read, not on the wall clock.
    server = Server(Sim(config.load()), token=TOKEN, log=io.StringIO(), hello_s=0.3, wall_tick_s=FAST_S,
                    clock=FakeClock(0.01))  # fmt: skip
    with socket.create_connection(("127.0.0.1", server.port)) as sock:
        server.run(100)  # far more reads of the clock than the 30 the deadline needs
        got = _read_to_close(sock)
    server.close()
    assert [m["code"] for m in got] == ["hello_timeout"]


def test_a_pacing_of_zero_is_refused() -> None:
    with pytest.raises(ValueError, match="wall_tick_s must be positive"):
        Server(Sim(config.load()), token=TOKEN, log=io.StringIO(), wall_tick_s=0.0)


def test_the_vendor_answers_what_the_player_says_without_a_change_of_state(tmp_path: Path) -> None:
    # Check run, 2026-11-24: three questions in a quiet alley got no answer, because the vendor spoke only when its
    # state changed. A say is a turn of talk now; the answer is a line, logged, and the session still replays.
    cfg = config.load()
    log = io.StringIO()
    log.write(META)
    sim = Sim(cfg)
    server = Server(sim, token=TOKEN, log=log, voice=Voice(cfg.npc.voice, cfg.npc.canned, None), wall_tick_s=FAST_S)
    with socket.create_connection(("127.0.0.1", server.port)) as sock:
        sock.sendall(_hello() + encode({"type": "say", "text": "what's going on in this alley?", "to": "vendor"}))
        server.run(30, start_after_auth=True)
        server.close()
        got = _read_to_close(sock)
    (answer,) = [m for m in got if m["type"] == "npc_line"]
    assert sim.vendor_state == "idle", "a precondition: nothing changed the vendor's state"
    assert (answer["reply"], answer["state"], answer["text"]) == (True, "idle", cfg.npc.canned["idle"][0])
    path = tmp_path / "session.jsonl"
    path.write_text(log.getvalue())
    assert check_replay(path), "an answer changes nothing the replay reads"


# --- B47 (2026-12-03): no test waits on the real tick ---------------------------------------------------------------


def test_a_test_cannot_build_a_server_at_the_real_pacing() -> None:
    # conftest's guard is what holds B47; this proves it can fail.
    with pytest.raises(AssertionError, match="B47"):
        Server(Sim(config.load()), token=TOKEN, log=io.StringIO())


def test_with_start_after_auth_the_world_starts_when_the_player_joins() -> None:
    # The session's first state is tick 1, the first tick run, and it reaches the client: no tick ran before the hello.
    server = Server(Sim(config.load()), token=TOKEN, log=io.StringIO(), wall_tick_s=FAST_S)
    with socket.create_connection(("127.0.0.1", server.port)) as sock:
        sock.sendall(_hello())
        server.run(3, start_after_auth=True)
        server.close()
        got = _read_to_close(sock)
    assert [m["tick"] for m in got if m["type"] == "state"] == [1, 2, 3]


def test_a_server_waiting_for_its_player_runs_no_tick_and_stops_when_asked() -> None:
    server = Server(Sim(config.load()), token=TOKEN, log=io.StringIO(), wall_tick_s=FAST_S)
    thread = threading.Thread(target=server.run, kwargs={"start_after_auth": True}, daemon=True)
    thread.start()
    with socket.create_connection(("127.0.0.1", server.port)):  # in, but no hello
        server.stop()
        thread.join(timeout=30)
    assert not thread.is_alive()
    assert server.sim.tick == 0
    server.close()


# --- review round 1 (2026-12-03), Wire integrity S2: the log never said when the player left ----------------------


def _a_session_whose_player_leaves(tmp_path: Path) -> Path:
    """Five ticks with the player in, then the player closes the client and five more ticks run without them."""
    log = io.StringIO()
    log.write(META)
    server = Server(Sim(config.load()), token=TOKEN, log=log, wall_tick_s=FAST_S)
    with socket.create_connection(("127.0.0.1", server.port)) as sock:
        sock.sendall(_hello())
        server.run(5, start_after_auth=True)
    assert server._client is not None
    select.select([server._client.sock], [], [], 5)  # the close has reached the server before the next tick
    server.run(10)
    server.close()
    path = tmp_path / "left.jsonl"
    path.write_text(log.getvalue())
    return path


def test_the_log_records_when_the_player_joins_and_leaves(tmp_path: Path) -> None:
    records = [json.loads(line) for line in _a_session_whose_player_leaves(tmp_path).read_text().splitlines()]
    seen = [(r["client"], r["tick"]) for r in records if "client" in r]
    assert seen == [("joined", 0), ("left", 5)]
    assert check_replay(tmp_path / "left.jsonl"), "the records change nothing a replay reads"


def test_play_time_counts_only_the_ticks_the_player_was_in(tmp_path: Path) -> None:
    m = session_metrics(_a_session_whose_player_leaves(tmp_path))
    assert m["replay_matches"]
    assert m["play_minutes"] == pytest.approx(5 * 0.1 / 60), "ticks 0 to 4, not the 10 the log ran"
    assert m["replayed"]["ticks"] == 5
    assert "(the player's ticks 0 to 5, of 10 logged)" in report(m)


# --- review round 1 (2026-12-03), Executor S1: what an answer is told ----------------------------------------------


def test_an_answer_is_made_in_the_vendors_current_state_and_told_what_it_is_about() -> None:
    cfg = config.load()
    prompts: list[str] = []
    voice = Voice(cfg.npc.voice, cfg.npc.canned, lambda prompt, timeout: (prompts.append(prompt), "Busy!")[1])
    sim = Sim(cfg)
    server = Server(sim, token=TOKEN, log=io.StringIO(), voice=voice, wall_tick_s=FAST_S)
    sim.vendor_doing = npc.Doing("warn", "crate")
    server._ask_for_lines([{"what": "npc", "state": "warn", "target": "crate"}])  # the vendor sees the crate burn
    server._hear(Say("what do I do?", "vendor"), {"type": "say", "text": "what do I do?", "to": "vendor"})
    lines = []
    while len(lines) < 2:  # the bark, then the answer, in the order they were asked
        voice._pending[0].result(timeout=10)
        lines += voice.ready()
    server.close()
    answer = lines[1]
    assert (answer.reply, answer.state) == (True, "warn")
    assert "the crate is burning and you can't put it out" in prompts[1]


def test_an_answer_in_comment_is_told_the_core_temperature_now() -> None:
    # Architecture N15 / Executor N7: the event's temperature was frozen when the vendor began to comment.
    cfg = config.load()
    prompts: list[str] = []
    voice = Voice(cfg.npc.voice, cfg.npc.canned, lambda prompt, timeout: (prompts.append(prompt), "Hot!")[1])
    sim = Sim(cfg)
    server = Server(sim, token=TOKEN, log=io.StringIO(), voice=voice, wall_tick_s=FAST_S)
    sim.vendor_doing = npc.Doing("comment")
    sim.heat.core_c = 110.0
    server._hear(Say("how bad is it?", "vendor"), {"type": "say", "text": "how bad is it?", "to": "vendor"})
    voice._pending[0].result(timeout=10)
    server.close()
    assert "overheating, at 110 C" in prompts[0]


def test_an_answer_is_logged_as_a_reply(tmp_path: Path) -> None:
    # Executor N6: the answer test said "logged" and never looked.
    cfg = config.load()
    log = io.StringIO()
    log.write(META)
    server = Server(
        Sim(cfg), token=TOKEN, log=log, voice=Voice(cfg.npc.voice, cfg.npc.canned, None), wall_tick_s=FAST_S
    )
    with socket.create_connection(("127.0.0.1", server.port)) as sock:
        sock.sendall(_hello() + encode({"type": "say", "text": "hi", "to": "vendor"}))
        server.run(3, start_after_auth=True)
        server.close()
    lines = [json.loads(x)["line"] for x in log.getvalue().splitlines() if '"line"' in x]
    assert [line["reply"] for line in lines] == [True]
    path = tmp_path / "said.jsonl"
    path.write_text(log.getvalue())
    m = session_metrics(path)
    assert (m["said"]["vendor"], m["voice"]["replies"]) == ({"said": 1, "heard": 1}, 1)  # type: ignore[index]
    assert "1 answering the player;" in report(m)
    assert "said: to the vendor 1 (1 heard), to the ai 0 (0 heard)" in report(m)


# --- delta round (2026-12-03), Executor-Wire S2: a cut-off log with a "left" record crashed metrics --------------


def test_metrics_read_a_cut_off_log_whose_player_left(tmp_path: Path) -> None:
    # The player leaves at tick 5, the server runs on and is killed before close() writes the end: the log's ticks
    # stop at its last intent, short of the "left" tick.
    log = io.StringIO()
    log.write(META)
    server = Server(Sim(config.load()), token=TOKEN, log=log, wall_tick_s=FAST_S)
    with socket.create_connection(("127.0.0.1", server.port)) as sock:
        sock.sendall(_hello() + encode({"type": "move", "dir": [1, 0], "effort": 1, "overdrive": False}))
        server.run(5, start_after_auth=True)
    assert server._client is not None
    select.select([server._client.sock], [], [], 5)
    server.run(10)  # no close(): cut off, as by a kill
    path = tmp_path / "cut.jsonl"
    path.write_text(log.getvalue())
    m = session_metrics(path)
    assert m["ended"] == "cut off"
    assert m["player_ticks"][1] <= m["logged_ticks"]
    server._sel.close()
    server._listener.close()


# --- delta round (2026-12-03), Executor-Wire S1: the shipped defaults had no test ----------------------------------


def test_by_default_a_server_paces_ticks_at_the_simulations_own_tick() -> None:
    # On the test's clock, so nothing waits: the guard refuses the default pacing only on the wall clock.
    sim = Sim(config.load())
    server = Server(sim, token=TOKEN, log=io.StringIO(), clock=FakeClock(sim.tick_s))
    server.close()
    assert server._wall_tick_s == sim.tick_s


def test_serve_by_default_starts_the_world_when_the_player_joins(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import slice2_server.__main__ as entry  # noqa: PLC0415 - the module whose run-file writer this test watches

    written, served = threading.Event(), threading.Event()
    real_write = entry.write_run_file

    def write_and_tell(path: Path, port: int, token: str) -> None:
        real_write(path, port, token)
        written.set()

    def player() -> None:  # joins once the run file is written, and stays in until serve is done
        assert written.wait(10)
        run = json.loads((tmp_path / "run" / "session.json").read_text())
        with socket.create_connection(("127.0.0.1", run["port"])) as sock:
            sock.sendall(_hello(run["token"]))
            served.wait(30)

    monkeypatch.setattr(entry, "write_run_file", write_and_tell)
    thread = threading.Thread(target=player, daemon=True)
    thread.start()
    serve(0.2, 0, llm=False, root=tmp_path, ticks=3, wall_tick_s=FAST_S)  # on this thread: serve sets signal handlers
    served.set()
    thread.join(timeout=30)
    (log_path,) = (tmp_path / "sessions").iterdir()
    records = [json.loads(line) for line in log_path.read_text().splitlines()]
    assert [(r["client"], r["tick"]) for r in records if r.get("client") == "joined"] == [("joined", 0)]


def test_a_session_ends_at_the_log_readers_bound(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Delta 4 (wire WY2, trust SF3; O135): the server stops at ``logbook.MAX_TICK`` (two hours of play), so it never
    writes a log its own reader refuses. Here the bound is 5 ticks, and nothing else stops the loop."""
    from slice2_server import server as server_module  # noqa: PLC0415 - the bound is read where the loop runs

    monkeypatch.setattr(server_module, "MAX_TICK", 5)
    log = io.StringIO()
    log.write(META)
    server = Server(Sim(config.load()), token=TOKEN, log=log, wall_tick_s=FAST_S)
    thread = threading.Thread(target=server.run, daemon=True)  # daemon: without the bound it would run on
    thread.start()
    thread.join(timeout=30)
    stopped = not thread.is_alive()
    server.stop()
    thread.join(timeout=30)
    server.close()
    assert stopped, "the session ran past the reader's bound"
    assert server.sim.tick == 5
    path = tmp_path / "session.jsonl"
    path.write_text(log.getvalue())
    assert check_replay(path)
