"""T2's list call (brief §4; plan step 3): the parts list, asked for and checked before any geometry.

- **The loop** is stage 1b's: up to 1 + retries attempts in one conversation, each retry appending the reply and its
  feedback, ending at a list that passes, a truncated reply (``parts_read``, cause ``truncated``; an overflow is
  one) or the last retry. Seeds are the schedule's list seeds (``seeds.call_seed``).
- **What is fed back** is the one fault's sentence (``feedback.list_message``), its names taken from the list as the
  model wrote it (``parts.judge_list``), so a message names a part only as the model did.
- **A ``parts_budget`` refusal** prints a warning naming the sample (its prompt's start and seed) as it happens
  (O164: loud) and is fed back like any fault; each list call's record carries its faults, so a sample's refusals
  are counted from its calls (``budget_refusals``) and a step's by the runner (plan step 5).
- **Each call** is kept whole (``calls.Call``) and recorded with its role, attempt and the loop's verdict (``passes``,
  ``faults``, ``fed_back``), extras the scorer re-derives (``records``).

Every call decodes under ``parts-1``'s grammar (brief §4), and ``parts.judge_list`` reads the whole reply as the list.
"""

from __future__ import annotations

import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from specgen1b import feedback as feedback_1b
from specgen1b.faults import Fault

from specgen1c import feedback, host, request
from specgen1c.engine import Engine
from specgen1c.parts import PartsList, judge_list, parts_schema
from specgen1c.seeds import LIST, RETRIES, call_seed
from specgen1c.texts import Texts, list_messages

BUDGET = "parts_budget"
Warn = Callable[[str], None]


def stderr(line: str) -> None:
    print(line, file=sys.stderr)


@dataclass(frozen=True)
class Listed:
    """The list call's outcome: its calls' records, in order, and the list that passed (None if none did)."""

    calls: tuple[dict[str, Any], ...]
    listed: PartsList | None


def ends(verdict: PartsList | Fault, attempt: int) -> bool:
    """Stage 1b's rule on a list: it passed, the reply was cut off, or the retries are spent."""
    if isinstance(verdict, PartsList):
        return True
    return (verdict.code, verdict.cause) == ("parts_read", "truncated") or attempt == RETRIES


def budget_warning(f: Fault, *, prompt: str, seed: int) -> str:
    """Names the sample for a reader: its prompt's first 40 characters, escaped, and its seed (every prompt runs at
    seeds 0 to 2, brief §7, so a seed alone names none). The record's sample key is the sample's identity."""
    at = dict(f.at)
    asks = f"the list asks for {at['count']}, the limit is {at['limit']}"
    return f"warning: parts_budget ({f.cause}) at {prompt[:40]!r}, seed {seed}: {asks}"


def budget_refusals(calls: Sequence[Mapping[str, Any]]) -> int:
    """A sample's ``parts_budget`` refusals, counted from its calls' records: the list call's and each round's
    revised list's alike (O164)."""
    return sum(1 for c in calls for f in c["faults"] if f["code"] == BUDGET)


def run_list(
    post: host.Post,
    *,
    clock: host.Clock,
    engine: Engine,
    decoding: Mapping[str, Any],
    texts: Texts,
    prompt: str,
    seed: int,
    warn: Warn = stderr,
) -> Listed:
    """One sample's list call, up to 1 + retries attempts."""
    messages = list_messages(texts, prompt)
    schema = parts_schema()
    records: list[dict[str, Any]] = []
    for attempt in range(RETRIES + 1):
        body = request.body(
            messages=messages, seed=call_seed(seed, LIST, attempt=attempt), engine=engine, decoding=decoding,
            schema=schema,
        )  # fmt: skip
        call = host.call(post, body, clock=clock)
        finish = "length" if call.context_overflow else call.finish  # an overflow is a truncated reply
        written, verdict = judge_list(call.content, finish)
        fault = None if isinstance(verdict, PartsList) else verdict
        record = {
            **call.record(role=LIST, round_=None, attempt=attempt),
            "passes": fault is None,
            "faults": feedback_1b.as_records([fault] if fault else []),
            "fed_back": None,
        }
        records.append(record)
        if fault is not None and fault.code == BUDGET:
            warn(budget_warning(fault, prompt=prompt, seed=seed))
        if ends(verdict, attempt):
            return Listed(tuple(records), None if fault else written)
        assert fault is not None
        record["fed_back"] = feedback.list_message(fault, written)
        messages = [
            *messages,
            {"role": "assistant", "content": call.content},
            {"role": "user", "content": record["fed_back"]},
        ]
    raise AssertionError("the last attempt always ends the loop")  # pragma: no cover - ends() holds at RETRIES
