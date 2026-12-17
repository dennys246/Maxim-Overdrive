"""A speaker's voice, the vendor's or the AI's: a local LLM writes its lines, and only its lines (plan §3.5, VS2).
Each speaker has its own ``Voice``, with its own persona and canned lines; the server says whose a line is.

Server side, not simulation: the voice does IO and takes wall-clock time, so it lives beside the tick loop and never
inside ``Sim``. Its output is text for the client and the session log. Nothing reads it back: no simulation code
imports this module, and a line can't become an act (``tests/test_voice.py`` holds both). The player's ``say`` gets an
answer, and its words go into later prompts; they can change what the vendor says, never what it does.

A request runs on one worker thread with a timeout, so a slow model never stalls a tick. Any failure (the server is
down, the call times out, the reply is malformed or empty) falls back to a canned line for the state, and the reason
is kept with the line: a fallback is reported, never silent.
"""

from __future__ import annotations

import http.client
import json
import time
import urllib.request
from collections import deque
from collections.abc import Callable, Mapping
from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import dataclass

Ask = Callable[[str, float], str]  # (prompt, timeout_s) -> reply text


@dataclass(frozen=True)
class VoiceParams:
    model: str
    host: str
    timeout_s: float
    max_words: int
    persona: str


@dataclass(frozen=True)
class Line:
    text: str
    state: str
    source: str  # "llm" or "canned"
    latency_s: float  # from the request to the line, queue included: what the player waited
    why_canned: str | None = None
    queued_s: float = 0.0  # of which waiting behind earlier requests on the one worker
    reply: bool = False  # an answer to the player's words, not a change of the vendor's state


class VoiceFailed(RuntimeError):
    """The model gave no usable line; the message says why."""


def ollama(params: VoiceParams) -> Ask:
    """A call to a local Ollama server on 127.0.0.1 (the LLM spike's setup): one non-streamed generation."""
    if not params.host.startswith("http://127.0.0.1:"):
        raise ValueError(f"the voice talks only to a local model, got {params.host!r}")

    def ask(prompt: str, timeout_s: float) -> str:
        body = json.dumps({"model": params.model, "prompt": prompt, "stream": False}).encode()
        request = urllib.request.Request(f"{params.host}/api/generate", body, {"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=timeout_s) as response:
                reply = json.loads(response.read())
        # urllib wraps only errors while sending; reading the reply can fail with any OSError (connection reset,
        # remote disconnected, timeout), an HTTPException (truncated body), or a ValueError (bytes that aren't
        # UTF-8, text that isn't JSON). Each is a failed line, reported, never a crash of the server.
        except (OSError, http.client.HTTPException, ValueError) as exc:
            raise VoiceFailed(f"{type(exc).__name__}: {exc}") from exc
        text = reply.get("response") if isinstance(reply, dict) else None
        if not isinstance(text, str):
            raise VoiceFailed("the reply had no response text")
        return text

    return ask


def cap(text: str, max_words: int) -> str:
    """One line, at most ``max_words`` words, without stage directions in asterisks or quotes around it."""
    words = text.replace("*", " ").strip().strip('"').split()
    return " ".join(words[:max_words])


class Voice:
    def __init__(
        self,
        params: VoiceParams,
        canned: Mapping[str, list[str]],
        ask: Ask | None,
        *,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        """``clock`` times latency and queueing: the wall clock in play, a test's own clock in tests."""
        self._params, self._canned, self._ask, self._clock = params, canned, ask, clock
        self._turn = dict.fromkeys(canned, 0)  # canned lines rotate per state, deterministically
        self._heard: deque[str] = deque(maxlen=3)
        self._pool = ThreadPoolExecutor(max_workers=1) if ask is not None else None
        self._pending: list[Future[Line]] = []
        self._answering: Future[Line] | None = None  # the one answer being generated, if any

    def busy(self) -> bool:
        """Whether an answer is still being generated: the server answers no more words until it is done."""
        return self._answering is not None and not self._answering.done()

    def heard(self, text: str) -> None:
        """What the player said, for the next prompts."""
        self._heard.append(text)

    def request(self, state: str, facts: str) -> Line | None:
        """Ask for a line for ``state``. With no model it returns the canned line at once; with one, it queues the
        request and its line arrives later from ``ready``."""
        return self._queue(state, self._prompt(state, facts), reply=False)

    def answer(self, state: str, facts: str, said: str) -> Line | None:
        """Answer what the player just said, in ``state``: a turn of talk, so the vendor replies without waiting
        for a change of state (owner, 2026-11-24, after a check run where three questions got no answer). The words
        are kept for later prompts too. Like ``request``, canned at once with no model, else later from ``ready``.

        One answer is in flight at a time: words said while one is being generated go into the next prompt instead of
        queueing a generation each, so chat never holds the vendor's state lines back by more than one answer."""
        if self.busy():
            self.heard(said)  # metrics count these from the log: lines said beside the answers given
            return None
        prompt = (
            f'{self._prompt_head(facts)}\nThe customer just said to you: "{said}".\n'
            f"Answer them out loud in one short line (at most {self._params.max_words} words), no stage directions."
        )
        self.heard(said)
        line = self._queue(state, prompt, reply=True)
        if line is None:
            self._answering = self._pending[-1]
        return line

    def _queue(self, state: str, prompt: str, *, reply: bool) -> Line | None:
        if self._pool is None or self._ask is None:
            return self._fallback(state, 0.0, "no model configured", reply=reply)
        asked = self._clock()
        self._pending.append(self._pool.submit(self._speak, self._ask, state, prompt, asked, reply))
        return None

    def ready(self) -> list[Line]:
        """The lines whose requests have finished, in the order they were asked: the finished ones at the front of
        the queue, up to the first that hasn't. A later line that finished first waits for the earlier ones (the
        worker can finish two between looks). One look per request, so a request that finishes while this runs is
        kept for the next call, never lost between two looks."""
        ready = 0
        while ready < len(self._pending) and self._pending[ready].done():
            ready += 1
        done, self._pending = self._pending[:ready], self._pending[ready:]
        return [f.result() for f in done]

    def close(self) -> None:
        if self._pool is not None:
            self._pool.shutdown(wait=False, cancel_futures=True)

    def _prompt_head(self, facts: str) -> str:
        heard = " ".join(f'The player said: "{t}".' for t in self._heard)
        return f"{self._params.persona}\nWhat is happening: {facts}. {heard}"

    def _prompt(self, state: str, facts: str) -> str:
        return (
            f"{self._prompt_head(facts)}\n"
            f"Say one short line out loud (at most {self._params.max_words} words), no stage directions."
        )

    def _speak(self, ask: Ask, state: str, prompt: str, asked: float, reply: bool) -> Line:
        queued = self._clock() - asked
        try:
            text = cap(ask(prompt, self._params.timeout_s), self._params.max_words)
        except VoiceFailed as exc:
            return self._fallback(state, self._clock() - asked, str(exc), queued, reply=reply)
        if not text:
            return self._fallback(state, self._clock() - asked, "the model said nothing", queued, reply=reply)
        return Line(text, state, "llm", self._clock() - asked, queued_s=queued, reply=reply)

    def _fallback(self, state: str, latency_s: float, why: str, queued_s: float = 0.0, *, reply: bool) -> Line:
        lines = self._canned[state]
        text = lines[self._turn[state] % len(lines)]
        self._turn[state] += 1
        return Line(text, state, "canned", latency_s, why, queued_s, reply)


def facts(event: Mapping[str, object]) -> str:
    """What the voice is told about a change of the vendor's state: plain words built from the event's fields."""
    target, core = event.get("target"), event.get("player_core_c")
    words = {
        "flee": "the fire's heat is on you and you are running for the alley's mouth",
        "douse": f"a fire has started on the {target} near your stall and you go to put it out",
        "doused": f"you just put out the fire on the {target}",
        "warn": f"the {target} is burning and you can't put it out",
        "comment": f"the customer's cyberware is overheating, at {core:.0f} C" if isinstance(core, float) else "",
        "idle": "it is quiet and you are back at your stall",
    }
    return words[str(event["state"])]


def ai_facts(event: Mapping[str, object]) -> str:
    """What the AI's voice is told: its state in plain words, and how often it has acted where it can be seen."""
    words = {
        "idle": "the room is quiet and you are watching the alley through your camera",
        "down": "your rack has tripped from the heat; you can't act until it cools",
        "fan_on": "you just switched on the fan that pulls the alley's air into your room",
        "fan_off": "you just switched off the fan, so the alley's hot air stays out of your room",
        "spray_room": "you just emptied your one water tank onto your own room, to save your rack",
        "spray_dumpster": "you just emptied your one water tank onto the burning dumpster in the alley",
        "spray_stall": "you just emptied your one water tank onto the vendor's burning stall",
    }
    exposure = event.get("exposure")
    seen = f"; you have acted {exposure} times where people could notice" if isinstance(exposure, int) else ""
    return words[str(event["state"])] + seen
