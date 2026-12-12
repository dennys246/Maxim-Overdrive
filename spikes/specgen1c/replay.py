"""The replay check (brief §6, plan step 2's exit test): stage 1c's client reruns a stage 1b dev run at ``engine-1``,
and every reply must be the one the run recorded, prompt by prompt, or the build stops.

The run is read by stage 1b's own reader (``records.read_run``) and driven by its loop (``loop.run_sample``), pack,
arm, instrument and seed, through stage 1c's chat (``chat.loop_chat`` with ``same_as_loop``): each request must be,
byte for byte, the body the loop built, or the check stops before it is sent. Every attempt's recorded fields are
compared, of two kinds:

- **the server's** (``SERVER_FIELDS``): what the reply was. A difference here is the client or the server.
- **the loop's** (``LOOP_FIELDS``): the seed sent, and what today's stage 1b code made of the replies (verdicts,
  faults, the feedback fed back). Stage 1b's frozen files have changed since its dev runs were recorded (the C2
  build, the second freeze; review F1, D-3), so a difference here names stage 1b's drift, not the client: a changed
  seed rule or feedback sentence would change the next request, and so every reply after it.

Run on the mini, against a freshly started server checked to be ``engine-1`` serving the run's model, whose weights'
SHA-256 is measured there and must be the run's:
``python -m specgen1c.replay --endpoint <url> --weights-sha256 <measured> --run <stage 1b dev run>``.
Exit 0: identical; 1: mismatches (the build stops); 2: the run or server is refused; 3: the server failed mid-run.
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
from specgen1b.records import read_run
from specgen1b.strict import FileRefused

from specgen1c import host, request
from specgen1c.calls import Call, CallFailed
from specgen1c.chat import NotTheLoopsRequest, loop_chat
from specgen1c.engine import Engine, ServerRefused, check_server, engine

PACKS_1B = Path(__file__).resolve().parents[1] / "specgen1b" / "packs"
SERVER_FIELDS = ("raw", "finish", "context_overflow", "reasoning_chars", "prompt_tokens", "completion_tokens")
LOOP_FIELDS = ("seed", "klass", "verdict", "m1_pass", "passes", "faults", "step5_ran", "diagnostics", "fed_back")
REPLAYED = "engine-1"


class ReplayRefused(RuntimeError):
    """The run can't be replayed here: it isn't a stage 1b B-arm dev run at engine-1's configuration."""


@dataclass(frozen=True)
class Mismatch:
    prompt_id: str
    attempt: int
    field: str
    recorded: object
    replayed: object

    @property
    def source(self) -> str:
        return "stage 1b's loop" if self.field in LOOP_FIELDS else "the server or the client"


@dataclass(frozen=True)
class Setting:
    """What a run's header fixes for its replay."""

    pack: Pack
    arm: str
    model_file: str
    weights_sha256: str
    engine: Engine
    decoding: dict[str, Any]


def setting(head: Mapping[str, Any], arms_yaml: Mapping[str, Any]) -> Setting:
    """The run's pack, arm and model, held to engine-1 (``read_run`` has checked the header's shape): a dev run of a
    local B arm, its engine and decoding engine-1's with thinking off, its model one arms.yaml freezes, its pack the
    one in stage 1b's packs/ by its SHA-256."""
    e, dec = engine(REPLAYED), request.decoding(arms_yaml, thinking=False)
    if head["run"]["split"] != "tuning" or head["arm"] not in B_ARMS:
        raise ReplayRefused(f"the replay check reruns a local B arm's dev run, not {head['arm']} on {head['run']}")
    if head["engine"] != {"llama_cpp": e.llama_cpp, "server_flags": e.server_flags}:
        raise ReplayRefused(f"the run's engine isn't {REPLAYED}'s: {head['engine']!r}")
    recorded = head["decoding"]
    if {k: recorded.get(k) for k in dec} != dec or recorded.get("max_output_tokens") != e.max_output_tokens:
        raise ReplayRefused(f"the run's decoding isn't {REPLAYED}'s with thinking off: {recorded!r}")
    model = head["model"]
    if arms_yaml["engine"]["models"].get(model["id"], {}).get("file") != model["file"]:
        raise ReplayRefused(f"the run's model {model['id']!r} isn't one arms.yaml freezes, file for file")
    path = PACKS_1B / f"pack_{head['pack']['number']:02d}.yaml"
    if not path.is_file():
        raise ReplayRefused(f"the run's pack {head['pack']['number']} isn't in stage 1b's packs")
    pack = read_pack(path, load_instrument())
    if pack.sha256 != head["pack"]["sha256"]:
        raise ReplayRefused(f"{path.name} isn't the pack the run used: its SHA-256 is {pack.sha256}")
    return Setting(pack, head["arm"], model["file"], model["weights_sha256"], e, dec)


def compare(
    prompt_id: str, recorded: Sequence[Mapping[str, Any]], replayed: Sequence[Mapping[str, Any]]
) -> list[Mismatch]:
    out = [
        Mismatch(prompt_id, i, f, r.get(f), p.get(f))
        for i, (r, p) in enumerate(zip(recorded, replayed, strict=False))
        for f in (*SERVER_FIELDS, *LOOP_FIELDS)
        if r.get(f) != p.get(f)
    ]
    if len(recorded) != len(replayed):
        out.append(Mismatch(prompt_id, min(len(recorded), len(replayed)), "attempts", len(recorded), len(replayed)))
    return out


def replay(samples: Sequence[Mapping[str, Any]], post: host.Post, s: Setting, *, clock: host.Clock) -> list[Mismatch]:
    """Every sample of the run, rerun with stage 1b's loop through stage 1c's chat, and where it differs."""
    pool = {p["id"]: p for p in prompts.tuning_pool()}
    inst, a, arms_yaml = load_instrument(), stage1b_arm(s.arm), protocol.load_arms()
    kept: list[Call] = []
    chat = loop_chat(
        post, clock=clock, engine=s.engine, decoding=s.decoding, schema=s.pack.schema(a), kept=kept,
        same_as_loop=True,
    )  # fmt: skip
    out: list[Mismatch] = []
    for sample in samples:
        key = sample["key"]
        if key["prompt_id"] not in pool:
            raise ReplayRefused(f"prompt {key['prompt_id']!r} isn't in the tuning pool")
        attempts = loop.run_sample(
            chat, pack=s.pack, arm=a, prompt_text=pool[key["prompt_id"]]["text"], seed=key["seed"], inst=inst,
            arms_yaml=arms_yaml,
        )  # fmt: skip
        out += compare(key["prompt_id"], sample["attempts"], attempts)
    return out


def _checked(args: argparse.Namespace) -> tuple[list[dict[str, Any]], Setting, host.Connection, str]:
    head, samples = read_run(args.run)
    s = setting(head, protocol.load_arms())
    if args.weights_sha256.strip().lower() != s.weights_sha256:
        raise ReplayRefused(f"the measured weights aren't the run's ({s.weights_sha256})")
    conn = host.Connection(args.endpoint, timeout_s=args.timeout_s)
    return samples, s, conn, check_server(conn.props(), s.engine, s.model_file)


def main(argv: list[str] | None = None, *, clock: host.Clock | None = None) -> int:
    """The check from the command line. ``clock`` is the host's real clock unless a test passes its own; it is read
    here, at the call, so a test's guard on ``host.wall_clock`` sees any test that forgets (review D-1)."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--endpoint", required=True)
    parser.add_argument("--weights-sha256", required=True)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--timeout-s", type=float, default=1800.0)
    args = parser.parse_args(argv)
    try:
        samples, s, conn, build = _checked(args)
        found = replay(samples, conn.post, s, clock=clock or host.wall_clock)
    except (ReplayRefused, ServerRefused, FileRefused, NotTheLoopsRequest) as exc:
        print(f"replay: refused: {exc}", file=sys.stderr)
        return 2
    except (CallFailed, OSError, json.JSONDecodeError) as exc:  # OSError: urllib's URLError and timeouts
        print(f"replay: the server failed: {exc}", file=sys.stderr)
        return 3
    for m in found:
        print(f"replay: {m.prompt_id} attempt {m.attempt}: {m.field} ({m.source}): {m.recorded!r}, now {m.replayed!r}")
    verdict = "identical" if not found else f"{len(found)} mismatches: the build stops (brief §6)"
    print(f"replay: {len(samples)} samples of {args.run.name} at {REPLAYED} ({build}): {verdict}")
    return 0 if not found else 1


if __name__ == "__main__":
    sys.exit(main())
