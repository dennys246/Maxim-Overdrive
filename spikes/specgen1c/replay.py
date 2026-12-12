"""The replay check (brief §6, plan step 2's exit test): stage 1c's client reruns a stage 1b dev run at ``engine-1``,
and every reply must be the one the run recorded, prompt by prompt, or the build stops.

The run is driven by stage 1b's own loop (``loop.run_sample``), pack, arm, instrument and seed, so all that is new is
the client: each request is built by ``request.body`` and must be, byte for byte, the body stage 1b's loop built
(else ``ReplayRefused`` before it is sent), then sent and read by ``host.call`` and ``calls``. A reply that differs
from the record is a mismatch, named by its prompt, attempt and field.

Run on the mini, against a server checked to be ``engine-1`` serving the run's model:
``python -m specgen1c.replay --endpoint <url> --run spikes/specgen1b/runs/k04/p04-tuning-k04-S-B3.jsonl``
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import protocol  # stage 1's, read-only
from specgen1b import loop, prompts
from specgen1b.arms import B_ARMS
from specgen1b.arms import arm as stage1b_arm
from specgen1b.instrument import load_instrument
from specgen1b.pack import Pack, read_pack
from specgen1b.strict import FileRefused, read_jsonl

from specgen1c import host, request
from specgen1c.engine import Engine, ServerRefused, check_server, engine

PACKS_1B = Path(__file__).resolve().parents[1] / "specgen1b" / "packs"
COMPARED = ("raw", "finish", "context_overflow", "reasoning_chars", "prompt_tokens", "completion_tokens")
REPLAYED = "engine-1"


class ReplayRefused(RuntimeError):
    """The run can't be replayed here: it isn't a stage 1b B-arm run at engine-1, or the new client would send another
    request than the one stage 1b's loop built."""


@dataclass(frozen=True)
class Mismatch:
    prompt_id: str
    attempt: int
    field: str
    recorded: object
    replayed: object


@dataclass(frozen=True)
class Setting:
    """What a run's header fixes for its replay."""

    pack: Pack
    arm: str
    model: str
    model_file: str
    engine: Engine
    arms_yaml: Mapping[str, Any]


def setting(head: Mapping[str, Any], arms_yaml: Mapping[str, Any]) -> Setting:
    """The run's pack, arm and model, held to engine-1: the header's engine and model file must be its and
    arms.yaml's, and its pack the one in stage 1b's packs/ by its SHA-256."""
    if head.get("kind") != "header" or head.get("format") != "specgen1b-run":
        raise ReplayRefused("the run's first line isn't a specgen1b-run header")
    if (head.get("run") or {}).get("split") != "tuning":
        raise ReplayRefused("the replay check reruns a dev run (the tuning split), never a test run")
    e = engine(REPLAYED)
    if head.get("engine") != {"llama_cpp": e.llama_cpp, "server_flags": e.server_flags}:
        raise ReplayRefused(f"the run's engine isn't {REPLAYED}'s: {head.get('engine')!r}")
    name, model = head.get("arm"), head.get("model", {}).get("id")
    if not isinstance(name, str) or name not in B_ARMS:
        raise ReplayRefused(f"the run's arm {name!r} isn't a local stage 1b B arm")
    model_file = arms_yaml["engine"]["models"].get(model, {}).get("file")
    if model_file is None or head["model"].get("file") != model_file:
        raise ReplayRefused(f"the run's model {model!r} isn't one arms.yaml freezes, file for file")
    pack_head = head.get("pack") or {}
    path = PACKS_1B / f"pack_{pack_head.get('number', 0):02d}.yaml"
    if not path.is_file():
        raise ReplayRefused(f"the run's pack {pack_head.get('number')!r} isn't in stage 1b's packs")
    pack = read_pack(path, load_instrument())
    if pack.sha256 != pack_head.get("sha256"):
        raise ReplayRefused(f"{path.name} isn't the pack the run used: its SHA-256 is {pack.sha256}")
    return Setting(pack, name, model, model_file, e, arms_yaml)


def checked_chat(post: host.Post, s: Setting, *, clock: host.Clock) -> loop.Chat:
    """A ``loop.Chat`` that sends ``request.body``'s request, once it is byte for byte the one the loop built."""

    def chat(built: dict[str, Any]) -> tuple[Any, float | None]:
        response_format = built.get("response_format")
        schema = response_format["json_schema"]["schema"] if response_format else None
        ours = request.body(
            messages=built["messages"], seed=built["seed"], engine=s.engine,
            decoding=request.decoding(s.arms_yaml), thinking=False, schema=schema,
        )  # fmt: skip
        if json.dumps(ours) != json.dumps(built):
            raise ReplayRefused("request.body builds another request than stage 1b's loop: the check stops")
        c = host.call(post, ours, clock=clock)
        return c.reply(), c.wall_s

    return chat


def compare(
    prompt_id: str, recorded: Sequence[Mapping[str, Any]], replayed: Sequence[Mapping[str, Any]]
) -> list[Mismatch]:
    out = [
        Mismatch(prompt_id, i, f, r[f], p[f])
        for i, (r, p) in enumerate(zip(recorded, replayed, strict=False))
        for f in COMPARED
        if r[f] != p[f]
    ]
    if len(recorded) != len(replayed):
        out.append(Mismatch(prompt_id, min(len(recorded), len(replayed)), "attempts", len(recorded), len(replayed)))
    return out


def replay(rows: Sequence[Mapping[str, Any]], chat: loop.Chat, s: Setting) -> list[Mismatch]:
    """Every sample of the run, rerun through ``chat`` with stage 1b's loop, and where its replies differ."""
    pool = {p["id"]: p for p in prompts.tuning_pool()}
    inst = load_instrument()
    out: list[Mismatch] = []
    for sample in rows:
        key = sample["key"]
        if key["prompt_id"] not in pool:
            raise ReplayRefused(f"prompt {key['prompt_id']!r} isn't in the tuning pool")
        attempts = loop.run_sample(
            chat, pack=s.pack, arm=stage1b_arm(s.arm), prompt_text=pool[key["prompt_id"]]["text"],
            seed=key["seed"], inst=inst, arms_yaml=s.arms_yaml,
        )  # fmt: skip
        out += compare(key["prompt_id"], sample["attempts"], attempts)
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--endpoint", required=True)
    parser.add_argument("--run", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        rows = read_jsonl(args.run)
        s = setting(rows[0], protocol.load_arms())
        conn = host.Connection(args.endpoint)
        build = check_server(conn.props(), s.engine, s.model_file)
        found = replay(rows[1:], checked_chat(conn.post, s, clock=host.wall_clock), s)
    except (ReplayRefused, ServerRefused, FileRefused) as exc:
        print(f"replay: refused: {exc}", file=sys.stderr)
        return 2
    for m in found:
        print(f"replay: {m.prompt_id} attempt {m.attempt}: {m.field} was {m.recorded!r}, now {m.replayed!r}")
    verdict = "identical" if not found else f"{len(found)} mismatches: the build stops (brief §6)"
    print(f"replay: {len(rows) - 1} samples of {args.run.name} at {REPLAYED} ({build}): {verdict}")
    return 0 if not found else 1


if __name__ == "__main__":
    sys.exit(main())
