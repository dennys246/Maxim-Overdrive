"""A call's request body (plan step 2): the messages, the seed, the engine's output cap, the decoding (stage 1's
samplers and thinking on or off), and the arm's schema when the server decodes under it.

Thinking is part of the decoding, so a run's pipeline, which holds its decoding (``records.pipeline``), names it:
T1's thinking-on and thinking-off runs are two pipelines, never one sample key (review A-2, F4). With thinking off at
``engine-1`` the body is stage 1b's ``loop.request_body``, key for key and in its order, so the bytes sent are the
same and the replay check (brief §6) can ask for identical replies. Thinking on asks the chat template for it in so
many words rather than leaning on the template's default, which a template edit could flip.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import generate  # stage 1's, read-only

from specgen1c.engine import Engine

DECODING_KEYS = ("temperature", "top_k", "top_p", "min_p", "repeat_penalty", "thinking")


def decoding(arms_yaml: Mapping[str, Any], *, thinking: bool) -> dict[str, Any]:
    """The decoding a pipeline names: stage 1's samplers (``generate.sampling``) and whether the model thinks."""
    return {**generate.sampling(arms_yaml), "thinking": thinking}


def check_decoding(decoding: object) -> None:
    """A decoding names every sampler and whether the model thinks, thinking a flag: the one check, which a
    request and a run record's pipeline both apply (round 1 AW-10)."""
    ok = isinstance(decoding, Mapping) and set(decoding) == set(DECODING_KEYS)
    if not (ok and type(decoding["thinking"]) is bool):  # type: ignore[index]
        raise ValueError(f"a decoding holds {list(DECODING_KEYS)}, thinking true or false: {decoding!r}")


def body(
    *,
    messages: list[dict[str, str]],
    seed: int,
    engine: Engine,
    decoding: Mapping[str, Any],
    schema: Mapping[str, Any] | None,
) -> dict[str, Any]:
    check_decoding(decoding)
    out: dict[str, Any] = {
        "messages": messages,
        "seed": seed,
        "max_tokens": engine.max_output_tokens,
        **{k: decoding[k] for k in DECODING_KEYS if k != "thinking"},
        "chat_template_kwargs": {"enable_thinking": decoding["thinking"]},
    }
    if schema is not None:
        out["response_format"] = {"type": "json_schema", "json_schema": {"name": "spec", "schema": dict(schema)}}
    return out
