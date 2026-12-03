"""The host side of a stage 1b run: the model behind a ``loop.Chat``, and the wall time of each call for M9's cost
(nothing scored reads it). This is the only stage 1b module that reads a clock or opens a connection, as
``simcore/host`` is in the engine (the determinism scan exempts it by name).

- **Local models** are stage 1's frozen llama-server (``generate.Server``), checked as stage 1 checks it (its build,
  model file, context and slots; ``generate.check_server``) and its weights against stage 1's ``freeze.sha256``.
- **C2,** the hosted ceiling diagnostic (brief §6), is Claude Fable 5.2 through Anthropic's Messages API under a
  150 dollar spend cap (O109), with the key in ``ANTHROPIC_API_KEY``, never in the tree (plan §7). The loop's
  request body is translated, never widened: the system turn becomes ``system``, the turns pass as they are, r1's
  schema goes through the SDK's own ``transform_schema`` into ``output_config.format`` (the API takes no numeric
  bounds, patterns or array lengths, so those return in the description and steps 1 to 5 check them, as for any
  reply), and A3's sampling (seed, temperature and the rest) is dropped, since the model takes none (O109). Thinking
  is always on and counts against ``max_tokens``, so C2 asks for 16,000 tokens where A3 asks for 4,096. No fallback
  model is configured: a refused request comes back as finish ``refusal`` and is fed back like any unreadable reply,
  never answered by another model under C2's name.
- **The spend cap** is held by a ledger beside the run file, one line per call's reported tokens, so a stopped and
  resumed run keeps counting what it spent, attempts of an unfinished sample included. Before each call the meter
  reserves the call's worst case (its request at two characters a token, every reply token at the output price) and
  refuses it if the ledger plus that would pass the cap.
"""

from __future__ import annotations

import datetime
import json
import time
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

import anthropic
import generate  # stage 1's, read-only

from specgen1b.loop import Chat

PROVIDERS = ("anthropic",)
# Anthropic's list prices in US dollars per million tokens (input, output), from the claude-api reference cached on
# 2026-11-03 (read 2026-12-02). Every input token is priced at the input rate, cache reads included, so the meter
# never counts less than the invoice.
PRICES_USD_PER_MTOK = {"claude-fable-5-2": (8.0, 40.0)}
C2_MAX_TOKENS = 16_000
C2_EFFORT = "high"  # O109
_SAMPLING = {"seed", "temperature", "top_k", "top_p", "min_p", "repeat_penalty", "chat_template_kwargs", "max_tokens"}
_KEPT = {"messages", "response_format"}
_FINISH = {"end_turn": "stop", "stop_sequence": "stop", "max_tokens": "length", "refusal": "refusal"}


class HostedNotBuilt(RuntimeError):
    """A C2 run names a provider or model the client doesn't have (O109 names one of each)."""


class SpendCapReached(RuntimeError):
    """The next call could pass C2's spend cap (O109): the run stops before making it."""


class HostedReplyRefused(RuntimeError):
    """A reply the loop can't read as C2's: another model answered, or it stopped for a reason a run never asks for."""


def timed(server: generate.Server) -> Chat:
    def chat(body: dict[str, Any]) -> tuple[generate.Reply, float | None]:
        started = time.monotonic()
        reply = server.chat(body)
        return reply, time.monotonic() - started

    return chat


def local(endpoint: str, arms_yaml: Mapping[str, Any], model: str) -> tuple[Chat, str]:
    """A checked local server's chat and its build_info, or ``generate.RunRefused``."""
    server = generate.Server(endpoint)
    runtime = generate.check_server(server.props(), arms_yaml, model)
    return timed(server), runtime


def today() -> str:
    """The UTC date a C2 run starts, for its header (brief §6)."""
    return datetime.datetime.now(datetime.UTC).date().isoformat()


def hosted_request(body: Mapping[str, Any], *, model: str) -> dict[str, Any]:
    """The Messages API request for one of the loop's bodies (``loop.request_body``)."""
    unknown = sorted(set(body) - _SAMPLING - _KEPT)
    if unknown:
        raise ValueError(f"C2 doesn't translate {unknown}: a body key it would drop unseen")
    system, *turns = body["messages"]
    if system.get("role") != "system" or not turns or any(t.get("role") not in ("user", "assistant") for t in turns):
        raise ValueError("C2 takes the system text, then user and assistant turns (pack.messages)")
    config: dict[str, Any] = {"effort": C2_EFFORT}
    if "response_format" in body:
        schema = body["response_format"]["json_schema"]["schema"]
        config["format"] = {"type": "json_schema", "schema": anthropic.transform_schema(dict(schema))}
    return {
        "model": model,
        "max_tokens": C2_MAX_TOKENS,
        "system": system["content"],
        "messages": [{"role": t["role"], "content": t["content"]} for t in turns],
        "output_config": config,
    }


class _Usage(Protocol):
    input_tokens: int
    output_tokens: int
    cache_creation_input_tokens: int | None
    cache_read_input_tokens: int | None


def input_tokens(usage: _Usage) -> int:
    return usage.input_tokens + (usage.cache_creation_input_tokens or 0) + (usage.cache_read_input_tokens or 0)


def hosted_reply(message: Any, *, model: str) -> generate.Reply:
    """Stage 1's reply for one API message: its text, its finish in the loop's words, and its tokens. Thinking is
    hidden by the API, so ``reasoning_chars`` is 0; its tokens are in ``completion_tokens``."""
    if message.model != model:
        raise HostedReplyRefused(f"C2 asked {model} and {message.model} answered")
    finish = _FINISH.get(message.stop_reason)
    if finish is None:
        raise HostedReplyRefused(f"C2's reply stopped for {message.stop_reason!r}, which a run never asks for")
    text = "".join(block.text for block in message.content if block.type == "text")
    return generate.Reply(text, finish, 0, input_tokens(message.usage), message.usage.output_tokens)


@dataclass
class Spend:
    """C2's meter: the ledger's total so far, the cap, and the model's prices (O109)."""

    ledger: Path
    cap_usd: float
    price_in: float
    price_out: float
    spent_usd: float = 0.0

    @classmethod
    def open(cls, ledger: Path, cap_usd: float, model: str) -> Spend:
        if not (0 < cap_usd < float("inf")):
            raise HostedNotBuilt(f"C2's spend cap is a positive number of dollars, not {cap_usd!r}")
        if model not in PRICES_USD_PER_MTOK:
            raise HostedNotBuilt(f"C2 has no price for {model!r}; it knows {sorted(PRICES_USD_PER_MTOK)}")
        price_in, price_out = PRICES_USD_PER_MTOK[model]
        meter = cls(ledger, cap_usd, price_in, price_out)
        generate.repair_tail(ledger)
        if ledger.exists():
            for line in ledger.read_text().splitlines():
                call = json.loads(line)
                meter.spent_usd += meter.cost(call["input_tokens"], call["output_tokens"])
        return meter

    def cost(self, tokens_in: int, tokens_out: int) -> float:
        return (tokens_in * self.price_in + tokens_out * self.price_out) / 1_000_000

    def reserve(self, request: Mapping[str, Any]) -> None:
        worst = self.cost(len(json.dumps(request)) // 2 + 1, int(request["max_tokens"]))
        if self.spent_usd + worst > self.cap_usd:
            raise SpendCapReached(
                f"C2 has spent ${self.spent_usd:.2f} of its ${self.cap_usd:.2f} cap; the next call could cost"
                f" ${worst:.2f}, so it isn't made (O109)"
            )

    def charge(self, usage: _Usage) -> None:
        tokens_in, tokens_out = input_tokens(usage), usage.output_tokens
        with self.ledger.open("a") as f:
            f.write(json.dumps({"input_tokens": tokens_in, "output_tokens": tokens_out}) + "\n")
        self.spent_usd += self.cost(tokens_in, tokens_out)


def hosted(provider: str, model: str, spend: Spend, client: Any = None) -> tuple[Chat, str]:
    """C2's chat (O109) and the SDK it runs on. Each call is metered before its reply is read, so a reply that is
    refused still counts against the cap."""
    if provider not in PROVIDERS:
        raise HostedNotBuilt(f"C2 has a client for {list(PROVIDERS)}, not {provider!r} (O109)")
    api = client if client is not None else anthropic.Anthropic(max_retries=6, timeout=900.0)

    def chat(body: dict[str, Any]) -> tuple[generate.Reply, float | None]:
        request = hosted_request(body, model=model)
        spend.reserve(request)
        started = time.monotonic()
        message = api.messages.create(**request)
        wall_s = time.monotonic() - started
        spend.charge(message.usage)
        return hosted_reply(message, model=model), wall_s

    return chat, f"anthropic-python {anthropic.__version__}"
