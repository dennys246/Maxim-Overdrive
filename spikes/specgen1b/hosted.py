"""C2, the hosted ceiling diagnostic (brief §6): what it asks the model, how it reads the reply, and its spend ledger.
Frozen, since every value here decides what C2 is asked or how much it may spend (O109, O110); ``serve.py`` holds the
client and the clock that call it.

- **The request** (``request``) translates the loop's body (``loop.request_body``), never widens it: the system turn
  becomes ``system``, the turns pass unchanged, and A3's sampling (seed, temperature and the rest) is dropped, since
  the model takes none (O109). Effort ``high`` (O109) and 16,000 tokens (O110): thinking is always on and counts
  against ``max_tokens``. The arm's schema goes through the SDK's ``transform_schema`` into ``output_config.format``.
  The API can't hold numeric bounds, patterns, string lengths or most array lengths, so those leave the constraint;
  every reply is then held to the arm's full schema on this side (``schema_errors``), and one that breaks it reads as
  a parse failure (O110), so C2 is scored on B2's output space.
- **The reply** (``reply``) is stage 1's ``generate.Reply``: its text, its finish in the loop's words, and every token
  the API reports. A safety decline is finish ``refusal``, which ends the sample (O110); a stop at the context window
  is an overflow, read as truncated, as a local server's is. Thinking is hidden by the API, so ``reasoning_chars`` is
  0 and its tokens are in ``completion_tokens``. No fallback model is configured, and a reply from any model but the
  one asked is refused.
- **The ledger** (``Spend``) holds the cap across stops and resumes. Before each call it writes the call's worst case
  (the request at two characters a token, every reply token at the output price, once per try the client may make),
  and refuses the call if the ledger plus that could pass the cap. After the reply it settles the call at the tokens
  the API reported, plus the worst case of each retry the client took, since a timed-out try may be billed. A call
  never settled (a crash, an error after the client's retries) stays counted at its worst case. Each input token is
  priced at the input rate; no request asks for caching, so no cache write is billed at more.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

import anthropic
import generate  # stage 1's, read-only
import jsonschema

from simcore.core.digest import digest
from specgen1b.strict import FileRefused, exact_keys, read_jsonl

PROVIDERS = ("anthropic",)
# Anthropic's list prices in US dollars per million tokens (input, output), from the claude-api reference cached on
# 2026-11-03 (read 2026-12-02).
PRICES_USD_PER_MTOK = {"claude-fable-5-2": (8.0, 40.0)}
MAX_TOKENS = 16_000  # O110
EFFORT = "high"  # O109
MAX_RETRIES = 2  # the client's own retries of one call; each is reserved at its worst case
PROBE_CAP_MAX_USD = 10.0  # O110: a probe's cap, apart from the final test's
DECLINED = "declined"  # the class of a provider's safety decline: never a world refusal (protocol.REFUSED)
_SAMPLING = {"seed", "temperature", "top_k", "top_p", "min_p", "repeat_penalty", "chat_template_kwargs", "max_tokens"}
_KEPT = {"messages", "response_format"}
_FINISH = {"end_turn": "stop", "stop_sequence": "stop", "max_tokens": "length", "refusal": "refusal"}
_OVERFLOW = "model_context_window_exceeded"


class HostedNotBuilt(RuntimeError):
    """A C2 run names a provider, model or cap the client doesn't have (O109, O110)."""


class SpendCapReached(RuntimeError):
    """The next call could pass C2's spend cap (O109): the run stops before making it."""


class HostedReplyRefused(RuntimeError):
    """A reply the loop can't read as C2's: another model answered, or it stopped for a reason a run never asks for."""


def sent_schema(schema: Mapping[str, Any]) -> dict[str, Any]:
    """What the API is given for the arm's schema: the SDK's own transform (O110)."""
    return anthropic.transform_schema(dict(schema))


def sent_schema_digest(schema: Mapping[str, Any]) -> str:
    return digest(sent_schema(schema))


def request(body: Mapping[str, Any], *, model: str) -> dict[str, Any]:
    """The Messages API request for one of the loop's bodies (``loop.request_body``)."""
    unknown = sorted(set(body) - _SAMPLING - _KEPT)
    if unknown:
        raise ValueError(f"C2 doesn't translate {unknown}: a body key it would drop unseen")
    system, *turns = body["messages"]
    if system.get("role") != "system" or not turns or any(t.get("role") not in ("user", "assistant") for t in turns):
        raise ValueError("C2 takes the system text, then user and assistant turns (pack.messages)")
    if any(t["role"] == "assistant" and not t["content"].strip() for t in turns):
        raise ValueError("C2 never sends an empty assistant turn: a decline ends the sample (O110)")
    config: dict[str, Any] = {"effort": EFFORT}
    if "response_format" in body:
        config["format"] = {
            "type": "json_schema",
            "schema": sent_schema(body["response_format"]["json_schema"]["schema"]),
        }
    return {
        "model": model,
        "max_tokens": MAX_TOKENS,
        "system": system["content"],
        "messages": [{"role": t["role"], "content": t["content"]} for t in turns],
        "output_config": config,
    }


class Usage(Protocol):
    input_tokens: int
    output_tokens: int
    cache_creation_input_tokens: int | None
    cache_read_input_tokens: int | None


def input_tokens(usage: Usage) -> int:
    return usage.input_tokens + (usage.cache_creation_input_tokens or 0) + (usage.cache_read_input_tokens or 0)


def reply(message: Any, *, model: str) -> generate.Reply:
    """Stage 1's reply for one API message, or ``HostedReplyRefused``."""
    if message.model != model:
        raise HostedReplyRefused(f"C2 asked {model} and {message.model} answered")
    tokens = (input_tokens(message.usage), message.usage.output_tokens)
    if message.stop_reason == _OVERFLOW:
        return generate.Reply("", None, 0, *tokens, context_overflow=True)
    finish = _FINISH.get(message.stop_reason)
    if finish is None:
        raise HostedReplyRefused(f"C2's reply stopped for {message.stop_reason!r}, which a run never asks for")
    text = "".join(block.text for block in message.content if block.type == "text")
    return generate.Reply(text, finish, 0, *tokens)


def schema_errors(value: object, schema: Mapping[str, Any]) -> bool:
    """Whether a parsed reply breaks the arm's full schema (O110), by the reference validator."""
    return next(jsonschema.Draft202012Validator(dict(schema)).iter_errors(value), None) is not None


@dataclass
class Spend:
    """C2's meter: what the ledger holds so far, the cap, and the model's prices (O109)."""

    ledger: Path
    cap_usd: float
    price_in: float
    price_out: float
    spent_usd: float = 0.0
    calls: int = 0

    @classmethod
    def open(cls, ledger: Path, cap_usd: float, model: str) -> Spend:
        if not (type(cap_usd) is float and 0 < cap_usd < float("inf")):
            raise HostedNotBuilt(f"C2's spend cap is a positive number of dollars, not {cap_usd!r}")
        if model not in PRICES_USD_PER_MTOK:
            raise HostedNotBuilt(f"C2 has no price for {model!r}; it knows {sorted(PRICES_USD_PER_MTOK)}")
        meter = cls(ledger, cap_usd, *PRICES_USD_PER_MTOK[model])
        generate.repair_tail(ledger)  # a line torn by a stop: its call's reservation, still read, holds its cost
        rows = read_jsonl(ledger) if ledger.exists() else []
        meter.spent_usd, meter.calls = _total(rows, ledger.name)
        return meter

    def cost(self, tokens_in: int, tokens_out: int) -> float:
        return (tokens_in * self.price_in + tokens_out * self.price_out) / 1_000_000

    def worst_try(self, req: Mapping[str, Any]) -> float:
        return self.cost(len(json.dumps(req)) // 2 + 1, int(req["max_tokens"]))

    def reserve(self, req: Mapping[str, Any]) -> int:
        """The call's number, after its worst case is in the ledger; or ``SpendCapReached``, writing nothing."""
        worst = self.worst_try(req) * (1 + MAX_RETRIES)
        if self.spent_usd + worst > self.cap_usd:
            raise SpendCapReached(
                f"C2 has spent ${self.spent_usd:.2f} of its ${self.cap_usd:.2f} cap; the next call could cost"
                f" ${worst:.2f}, so it isn't made (O109)"
            )
        self.calls += 1
        self._write({"call": self.calls, "reserved_usd": worst})
        self.spent_usd += worst
        return self.calls

    def settle(self, call: int, req: Mapping[str, Any], usage: Usage, retries: int) -> None:
        """Replace the call's reservation by what it cost: its reported tokens, and each retry at its worst case."""
        settled = self.cost(input_tokens(usage), usage.output_tokens) + retries * self.worst_try(req)
        self._write({"call": call, "settled_usd": settled})
        self.spent_usd += settled - self.worst_try(req) * (1 + MAX_RETRIES)

    def _write(self, row: Mapping[str, Any]) -> None:
        with self.ledger.open("a") as f:
            f.write(json.dumps(row) + "\n")


def _total(rows: list[dict[str, Any]], name: str) -> tuple[float, int]:
    """Every call at its settled cost, or at its reservation if it never settled; and the last call's number."""
    reserved: dict[int, float] = {}
    settled: dict[int, float] = {}
    for n, row in enumerate(rows, start=1):
        kind = "reserved_usd" if "reserved_usd" in row else "settled_usd"
        exact_keys(row, {"call", kind}, f"{name} line {n}")
        call, usd = row["call"], row[kind]
        if type(call) is not int or call < 1 or type(usd) is not float or usd < 0:
            raise FileRefused(f"{name} line {n}: a call is a whole number from 1 and its cost a dollar amount from 0")
        book = reserved if kind == "reserved_usd" else settled
        if call in book or (kind == "settled_usd" and call not in reserved):
            raise FileRefused(f"{name} line {n}: call {call} appears twice as {kind}, or is settled unreserved")
        book[call] = usd
    return sum(settled.get(c, r) for c, r in reserved.items()), max(reserved, default=0)
