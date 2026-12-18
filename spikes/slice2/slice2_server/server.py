"""The slice's server loop: one client, a fixed 0.1 s tick paced to the wall clock, a session log.

The wall clock only decides when the next tick runs; ``Sim.step`` always advances exactly one tick of simulated
time. If a tick runs late by more than a whole tick, the server resets its deadline instead of running ticks back to
back to catch up: the world slows (time dilation) rather than skipping or bunching physics, and the overrun is
counted. Sockets are non-blocking under one ``selectors`` loop, so a slow client never stalls the tick.

Security (CLAUDE.md, Game engineering): binds 127.0.0.1 only; the first frame must be ``hello`` with the per-launch
token (compared in constant time); HTTP is refused at the first bytes (``wire``); a second client is refused.
"""

from __future__ import annotations

import hmac
import json
import selectors
import socket
import threading
import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import IO

from maxim_overdrive import data
from slice2_server import WIRE_VERSION, alley, hearing
from slice2_server.intents import Intent, Say, parse_client
from slice2_server.logbook import MAX_TICK
from slice2_server.sim import Sim
from slice2_server.view import SEE_THROUGH, client_state
from slice2_server.voice import Line, Voice, ai_facts, facts
from slice2_server.wire import FrameReader, WireRefused, encode

MAX_OUTBOX = 8 << 20  # a client this far behind isn't reading; drop it rather than buffer without bound
STATS_EVERY = 50  # ticks between printed and logged stats


@dataclass
class Client:
    sock: socket.socket
    accepted_at: float  # on the server's clock, for the hello deadline
    reader: FrameReader = field(default_factory=FrameReader)
    outbox: bytearray = field(default_factory=bytearray)
    authed: bool = False


@dataclass
class Meter:
    """Tick CPU and snapshot cost over a window of ticks: what B5's budgets will be set from (plan §3.1)."""

    ticks: int = 0
    tick_cpu_s: float = 0.0
    tick_cpu_max_s: float = 0.0
    encode_cpu_s: float = 0.0
    state_bytes: int = 0
    overruns: int = 0

    def add(self, tick_cpu: float, encode_cpu: float, nbytes: int) -> None:
        self.ticks += 1
        self.tick_cpu_s += tick_cpu
        self.tick_cpu_max_s = max(self.tick_cpu_max_s, tick_cpu)
        self.encode_cpu_s += encode_cpu
        self.state_bytes += nbytes

    def report(self) -> dict[str, float]:
        n = max(self.ticks, 1)
        return {
            "ticks": self.ticks,
            "tick_cpu_ms_mean": 1e3 * self.tick_cpu_s / n,
            "tick_cpu_ms_max": 1e3 * self.tick_cpu_max_s,
            "encode_cpu_ms_mean": 1e3 * self.encode_cpu_s / n,
            "state_kb_mean": self.state_bytes / n / 1024,
            "overruns": self.overruns,
        }


class Server:
    def __init__(
        self,
        sim: Sim,
        *,
        token: str,
        log: IO[str],
        port: int = 0,
        voice: Voice | None = None,
        ai_voice: Voice | None = None,
        hello_s: float = 5.0,
        wall_tick_s: float | None = None,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        """``wall_tick_s`` is the wall time each tick is paced to: the simulation's own tick in play, so the world runs
        in real time, and shorter in tests, which run ticks as fast as they like. It never changes a tick's length.
        ``clock`` paces the ticks and times the hello deadline: the wall clock in play, a test's own clock where a
        test needs time to pass (B47)."""
        self.sim, self._token, self._log, self._hello_s, self._clock = sim, token, log, hello_s, clock
        self._wall_tick_s = sim.tick_s if wall_tick_s is None else wall_tick_s
        if not self._wall_tick_s > 0:  # zero or less would spin the loop without pacing anything
            raise ValueError(f"wall_tick_s must be positive, got {wall_tick_s}")
        self._listener = socket.create_server(("127.0.0.1", port))
        self._listener.setblocking(False)
        self.port: int = self._listener.getsockname()[1]
        self._sel = selectors.DefaultSelector()
        self._sel.register(self._listener, selectors.EVENT_READ)
        self._client: Client | None = None
        self._pending: list[tuple[Intent, dict[str, object]]] = []
        self.meter = Meter()
        self._voice = voice  # the vendor's lines: server side, never read by the simulation
        self._ai_voice = ai_voice  # the AI's, through its camera's speaker: the same, never read by the simulation
        self._stop = threading.Event()
        self._last_npc_event: Mapping[str, object] = {"state": "idle"}  # what the vendor last saw, for its answers
        self._last_ai_event: Mapping[str, object] = {"state": "idle"}  # the AI's last change of state, for its answers
        self._last_ai_answer: int | None = None  # the tick of its last answer: answers keep a gap (hearing.hear)

    # The loop ---------------------------------------------------------------------------------------------------

    def run(self, ticks: int | None = None, *, start_after_auth: bool = False) -> None:
        """Serve until ``stop``, or for ``ticks`` ticks. The stop is checked only between ticks, so a tick always
        runs whole: the state the final digest records is one replay can reach. With ``start_after_auth`` the first
        tick waits for a client's hello, so a session's world starts when its player joins (B47: a test then knows
        every tick runs with its client in). A session ends at ``logbook.MAX_TICK``, two hours of play, at most."""
        deadline = self._clock()
        # never past the log reader's bound, so the server never writes a log its own replay refuses (delta 4, WY2)
        last = MAX_TICK if ticks is None else min(ticks, MAX_TICK)
        while not self._stop.is_set() and self.sim.tick < last:
            waiting = start_after_auth and self.sim.tick == 0 and not (self._client is not None and self._client.authed)
            timeout = self._wall_tick_s if waiting else max(0.0, deadline - self._clock())
            for key, events in self._sel.select(timeout):
                self._ready(key.fileobj, events)  # type: ignore[arg-type]
            self._deliver_lines()
            self._enforce_hello_deadline()
            if waiting:
                deadline = self._clock()  # the first tick runs at once after the hello
            elif self._clock() >= deadline:
                self._tick()
                deadline += self._wall_tick_s
                if self._clock() - deadline > self._wall_tick_s:
                    self.meter.overruns += 1
                    deadline = self._clock()

    def _enforce_hello_deadline(self) -> None:
        """A connection that hasn't said hello in ``hello_s`` is closed, so a silent local process can't hold the
        only client slot."""
        c = self._client
        if c is not None and not c.authed and self._clock() - c.accepted_at > self._hello_s:
            self._refuse(WireRefused("hello_timeout", f"no hello within {self._hello_s:g} s"))

    def stop(self) -> None:
        """Ask the loop to end after its current tick. Safe from a signal handler or another thread."""
        self._stop.set()

    def close(self, *, clean: bool = True) -> None:
        """Close down. A clean close logs the final digest; after a crash the state is a half-applied tick, so the
        log says where it crashed instead, and keeps that tick's intents for replay to reach the crash. Intents still
        waiting for the next tick are dropped unlogged, as they always were: since O199 the player was already told
        who heard a say among them, so words in the last tick before a stop can show as heard and not be in the log
        (fix pass review, DR2)."""
        if clean:
            self._log_line({"end": {"tick": self.sim.tick, "digest": self.sim.digest()}})
        else:
            self._log_line({"crashed": {"tick": self.sim.tick}})
        if self._client is not None:
            self._drop("server closing")
        self._sel.close()
        self._listener.close()
        for voice in (self._voice, self._ai_voice):
            if voice is not None:
                voice.close()

    def _tick(self) -> None:
        pending, self._pending = self._pending, []
        if pending:
            self._log_line({"tick": self.sim.tick, "intents": [raw for _, raw in pending]})
        start = time.thread_time()
        events = self.sim.step([intent for intent, _ in pending])
        tick_cpu = time.thread_time() - start
        start = time.thread_time()
        message = encode(client_state(self.sim))
        self.meter.add(tick_cpu, time.thread_time() - start, len(message))
        if self._client is not None and self._client.authed:  # the world goes only to a peer that gave the token
            for event in events:
                self._send(encode(event))
            self._send(message)
        self._ask_for_lines(events)
        if self.sim.tick % STATS_EVERY == 0:
            self._report()

    def _ask_for_lines(self, events: list[dict[str, object]]) -> None:
        """A change of the vendor's state, or of the AI's to anything but idle, asks that speaker's voice for a line;
        a canned line (no model) comes back at once."""
        for event in events:
            if event["what"] == "npc":
                self._last_npc_event = event
                self._say(self._voice, "vendor", lambda v, e=event: v.request(str(e["state"]), facts(e)))
            elif event["what"] == "ai":
                self._last_ai_event = event
                if event["state"] != "idle":
                    self._say(self._ai_voice, "ai", lambda v, e=event: v.request(str(e["state"]), ai_facts(e)))

    def _hear(self, said: Say, message: dict[str, object]) -> list[tuple[Intent, dict[str, object]]]:
        """Words reach the listener the player named, if it is in range (``hearing``). The say is logged with whether
        it was heard, and the AI's ask beside it, which replay reads, never the words. The client is told at once who
        heard (O199). The one who hears may answer; the answer is a line and nothing else."""
        busy = self._ai_voice is None or self._ai_voice.busy()
        heard = hearing.hear(self.sim, said, voice_busy=busy, last_answer_tick=self._last_ai_answer)
        self._tell_heard(said.to, heard)
        if heard.heard and said.to == "vendor":
            seen = {**self._last_npc_event, "player_core_c": self.sim.heat.core_c}
            self._say(self._voice, "vendor", lambda v: v.answer(self.sim.vendor_state, facts(seen), said.text))
        elif heard.ask is not None and heard.ask.answered:
            self._last_ai_answer = self.sim.tick
            seen = {**self._last_ai_event, "exposure": self.sim.dc.exposure}
            self._say(self._ai_voice, "ai", lambda v: v.answer(self.sim.dc.ai_state, ai_facts(seen), said.text))
        elif heard.ask is not None and self._ai_voice is not None:
            self._ai_voice.heard(said.text)  # unanswered, but its next prompt still hears them
        records = hearing.record(message, heard)
        logged = [replace(said, heard=heard.heard)] + ([heard.ask] if heard.ask is not None else [])
        return list(zip(logged, records, strict=True))

    def _tell_heard(self, to: str, heard: hearing.Heard) -> None:
        """The player sees whether their words reached the listener they chose, and what the AI took them to ask."""
        if self._client is not None and self._client.authed:
            act = heard.ask.act if heard.ask is not None else None
            self._send(encode({"type": "heard", "to": to, "heard": heard.heard, "act": act}))

    def _say(self, voice: Voice | None, speaker: str, ask: Callable[[Voice], Line | None]) -> None:
        if voice is not None:
            line = ask(voice)
            if line is not None:
                self._send_line(line, speaker)

    def _deliver_lines(self) -> None:
        for voice, speaker in ((self._voice, "vendor"), (self._ai_voice, "ai")):
            if voice is not None:
                for line in voice.ready():
                    self._send_line(line, speaker)

    def _send_line(self, line: Line, speaker: str) -> None:
        """To the client, and to the session log as telemetry (replay ignores it: a line changes nothing)."""
        message = line_record(line, speaker)
        self._log_line({"line": message, "tick": self.sim.tick})
        if self._client is not None and self._client.authed:
            self._send(encode(message))

    def _report(self) -> None:
        stats = self.meter.report()
        self._log_line({"stats": stats, "tick": self.sim.tick, "work_j": self.sim.body.work_j})
        print(" ".join(f"{k}={v:.2f}" for k, v in stats.items()), flush=True)
        self.meter = Meter()

    # Sockets ----------------------------------------------------------------------------------------------------

    def _ready(self, sock: socket.socket, events: int) -> None:
        if sock is self._listener:
            self._accept()
            return
        if events & selectors.EVENT_READ:
            self._read()
        if events & selectors.EVENT_WRITE and self._client is not None:
            self._flush()

    def _accept(self) -> None:
        conn, _ = self._listener.accept()
        if self._client is not None:
            conn.close()  # one player in the slice
            return
        conn.setblocking(False)
        self._client = Client(conn, self._clock())
        self._sel.register(conn, selectors.EVENT_READ)

    def _read(self) -> None:
        assert self._client is not None
        try:
            data_in = self._client.sock.recv(65536)
        except ConnectionError as exc:
            self._drop(f"recv failed: {exc}")
            return
        if not data_in:
            self._drop("client closed")
            return
        try:
            for message in self._client.reader.feed(data_in):
                self._handle(message)
                if self._client is None:  # handling it dropped the client (a failed reply): the rest is moot
                    return
        except WireRefused as exc:
            self._refuse(exc)

    def _handle(self, message: dict[str, object]) -> None:
        assert self._client is not None
        if not self._client.authed:
            self._hello(message)
            return
        try:
            intent = parse_client(message)
        except WireRefused as exc:  # a malformed intent gets an error reply and changes nothing
            self._send(encode({"type": "error", "code": exc.code, "detail": exc.detail}))
            return
        if isinstance(intent, Say):  # words reach a voice, and the AI as a logged request; never an act
            self._pending += self._hear(intent, message)
            return
        self._pending.append((intent, message))

    def _hello(self, message: dict[str, object]) -> None:
        token = message.get("token")
        ok = isinstance(token, str) and hmac.compare_digest(token.encode(), self._token.encode())
        if message.get("type") != "hello" or message.get("version") != WIRE_VERSION or not ok:
            raise WireRefused("bad_hello", f"the first frame must be a {WIRE_VERSION} hello with this launch's token")
        assert self._client is not None
        self._client.authed = True
        self._log_line({"client": "joined", "tick": self.sim.tick})  # telemetry: when the player's minutes start
        self._send(encode(self._welcome()))

    def _welcome(self) -> dict[str, object]:
        f = self.sim.frame
        table = data.materials()
        palette = {str(m.id): list(m.color_rgb) for m in table.by_id.values()}
        see_through = sorted(table.by_name[name].id for name in SEE_THROUGH)
        m = self.sim.config.ai.mind
        return {"type": "welcome", "version": WIRE_VERSION, "shape": list(f.shape), "dx_m": f.dx_m,
                "tick_s": self.sim.tick_s, "palette": palette, "see_through": see_through,
                "ai_camera": [m.camera_x, m.camera_y, m.camera_z],
                "room_box": [[alley.DATA_CENTER_X[0], alley.DATA_CENTER_Y[0], alley.FLOOR_TOP_M],
                             [alley.DATA_CENTER_X[1], alley.DATA_CENTER_Y[1], alley.WALL_TOP_M]]}  # fmt: skip

    def _refuse(self, exc: WireRefused) -> None:
        self._send(encode({"type": "error", "code": exc.code, "detail": exc.detail}))
        if self._client is not None:  # _send drops a client that isn't reading
            self._flush()
            self._drop(str(exc))

    def _send(self, frame: bytes) -> None:
        if self._client is None:
            return
        self._client.outbox += frame
        if len(self._client.outbox) > MAX_OUTBOX:
            self._drop("client is not reading")
            return
        self._flush()

    def _flush(self) -> None:
        assert self._client is not None
        c = self._client
        try:
            sent = c.sock.send(c.outbox)
        except BlockingIOError:
            sent = 0
        except ConnectionError as exc:
            self._drop(f"send failed: {exc}")
            return
        del c.outbox[:sent]
        self._sel.modify(c.sock, selectors.EVENT_READ | (selectors.EVENT_WRITE if c.outbox else 0))

    def _drop(self, why: str) -> None:
        assert self._client is not None
        print(f"client dropped: {why}", flush=True)
        if self._client.authed:  # telemetry: when the player's minutes end (replay ignores it)
            self._log_line({"client": "left", "why": why, "tick": self.sim.tick})
        self._sel.unregister(self._client.sock)
        self._client.sock.close()
        self._client = None

    def _log_line(self, record: dict[str, object]) -> None:
        self._log.write(json.dumps(record, separators=(",", ":")) + "\n")
        self._log.flush()


def line_record(line: Line, speaker: str) -> dict[str, object]:
    """A spoken line as the client and the session log get it."""
    return {
        "type": "npc_line",
        "speaker": speaker,
        "text": line.text,
        "state": line.state,
        "source": line.source,
        "latency_s": line.latency_s,
        "queued_s": line.queued_s,
        "why_canned": line.why_canned,
        "reply": line.reply,
    }


def write_run_file(path: Path, port: int, token: str) -> None:
    """Where the client finds this launch's port and token: a file only the owner can read, inside the worktree."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.touch(mode=0o600, exist_ok=True)
    path.chmod(0o600)
    path.write_text(json.dumps({"port": port, "token": token}))
