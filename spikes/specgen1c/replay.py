"""The replay check (brief §6, plan step 2's exit test): stage 1c's client reruns a stage 1b dev run at ``engine-1``,
and every reply must be the one the run recorded, prompt by prompt, or the build stops.

The run is read by stage 1b's own reader (``records.read_run``) and driven by its loop (``loop.run_sample``), pack,
arm, instrument and seed, through stage 1c's chat (``chat.loop_chat`` with ``same_as_loop``): each request must be,
byte for byte, the body the loop built, or the check stops before it is sent. Every attempt's recorded fields are
compared, of two kinds:

- **the server's** (``SERVER_FIELDS``): what the reply was. A difference here is the client or the server.
- **the loop's** (``LOOP_FIELDS``): the seed, and what today's stage 1b code made of the replies (verdicts,
  faults, the feedback fed back). Stage 1b's frozen files have changed since its dev runs were recorded (the C2
  build, the second freeze; review F1, D-3), so a difference here names stage 1b's drift, not the client: a changed
  seed rule or feedback sentence would change the next request, and so every reply after it.

Run on the mini, against a freshly started server checked to be ``engine-1`` serving the run's model, whose weights'
SHA-256 is measured there and must be the run's:
``python -m specgen1c.replay --endpoint <url> --weights-sha256 <measured> --run <stage 1b dev run>``.
Exit 0: identical; 1: mismatches (the build stops); 2: the run or server is refused, or a local file can't be read;
3: the server failed (it could not be reached, timed out, or answered something that isn't a reply).
"""

from __future__ import annotations

import argparse
import sys
import urllib.parse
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

from simcore.core.digest import digest
from specgen1c import host, request
from specgen1c.calls import Call, CallFailed
from specgen1c.chat import NotTheLoopsRequest, loop_chat
from specgen1c.engine import Engine, ServerRefused, check_server, engine

PACKS_1B = Path(__file__).resolve().parents[1] / "specgen1b" / "packs"
SERVER_FIELDS = ("raw", "finish", "context_overflow", "reasoning_chars", "prompt_tokens", "completion_tokens")
LOOP_INPUT = ("seed",)  # what the loop sends, before any reply: compared first
LOOP_OUTCOMES = ("klass", "verdict", "m1_pass", "passes", "faults", "step5_ran", "diagnostics", "fed_back")
LOOP_FIELDS = (*LOOP_INPUT, *LOOP_OUTCOMES)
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


def _at(head: Mapping[str, Any], path: str, kind: type) -> Any:
    """The header's value at ``path`` (dotted), refused unless it is there and of ``kind``: ``read_run`` checks a
    header's keys, not every value this check reads (delta W-1)."""
    node: object = head
    for key in path.split("."):
        if not (isinstance(node, Mapping) and key in node):
            raise ReplayRefused(f"the run's header has no {path}")
        node = node[key]
    if not isinstance(node, kind) or (kind is int and isinstance(node, bool)):
        raise ReplayRefused(f"the run's header's {path} is {type(node).__name__}, not {kind.__name__}")
    return node


def setting(head: Mapping[str, Any], arms_yaml: Mapping[str, Any]) -> Setting:
    """The run's pack, arm and model, held to engine-1 and to today's files: a dev run of a local B arm, its engine
    and decoding engine-1's with thinking off, its model one arms.yaml freezes, its prompts today's dev file and its
    pack and schema today's by their hashes. A request built from a drifted prompt or schema would read as the
    server's difference, so it is refused here (delta D SF-1)."""
    e, dec = engine(REPLAYED), request.decoding(arms_yaml, thinking=False)
    arm_name = _at(head, "arm", str)
    if _at(head, "run.split", str) != "tuning" or arm_name not in B_ARMS:
        raise ReplayRefused(f"the replay check reruns a local B arm's dev run, not {arm_name} on {head['run']}")
    if _at(head, "engine", dict) != {"llama_cpp": e.llama_cpp, "server_flags": e.server_flags}:
        raise ReplayRefused(f"the run's engine isn't {REPLAYED}'s: {head['engine']!r}")
    recorded = _at(head, "decoding", dict)
    if {k: recorded.get(k) for k in dec} != dec or recorded.get("max_output_tokens") != e.max_output_tokens:
        raise ReplayRefused(f"the run's decoding isn't {REPLAYED}'s with thinking off: {recorded!r}")
    _check_retries(recorded)
    model_id, model_file = _at(head, "model.id", str), _at(head, "model.file", str)
    if arms_yaml["engine"]["models"].get(model_id, {}).get("file") != model_file:
        raise ReplayRefused(f"the run's model {model_id!r} isn't one arms.yaml freezes, file for file")
    if _at(head, "prompts.sha256", str) != protocol.sha256_file(protocol.HERE / protocol.SPLITS["dev"]):
        raise ReplayRefused("the run's prompts aren't today's dev prompts by their SHA-256")
    pack = _pack(head)
    if _at(head, "schema_digest", str) != digest(dict(pack.schema(stage1b_arm(arm_name)))):
        raise ReplayRefused("the arm's schema today isn't the one the run sent")
    return Setting(pack, arm_name, model_file, _at(head, "model.weights_sha256", str), e, dec)


def _check_retries(recorded: Mapping[str, Any]) -> None:
    """The run's retry count and seed rule's label are today's stage 1b's, refused before anything is sent, not read
    later as the server's through a different number of attempts (delta 3, D3-3). A rule changed behind the same
    label is caught after, by the ``seed`` comparison."""
    today = {"retries": load_instrument().retries, "retry_seed": protocol.RETRY_SEED}
    if {k: recorded.get(k) for k in today} != today:
        raise ReplayRefused(f"the run's retry rule isn't today's stage 1b's {today!r}: stage 1b has drifted")


def _pack(head: Mapping[str, Any]) -> Pack:
    number = _at(head, "pack.number", int)
    path = PACKS_1B / f"pack_{number:02d}.yaml"
    if not path.is_file():
        raise ReplayRefused(f"the run's pack {number} isn't in stage 1b's packs")
    pack = read_pack(path, load_instrument())
    if pack.sha256 != _at(head, "pack.sha256", str):
        raise ReplayRefused(f"{path.name} isn't the pack the run used: its SHA-256 is {pack.sha256}")
    return pack


def compare(
    prompt_id: str, recorded: Sequence[Mapping[str, Any]], replayed: Sequence[Mapping[str, Any]]
) -> list[Mismatch]:
    out = [
        Mismatch(prompt_id, i, f, r.get(f), p.get(f))
        for i, (r, p) in enumerate(zip(recorded, replayed, strict=False))
        for f in (*LOOP_INPUT, *SERVER_FIELDS, *LOOP_OUTCOMES)  # cause before effect: what was sent, what came back,
        # then what the loop made of it, so the first line names the layer that moved (delta 3, D3-1)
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


def _check_endpoint(endpoint: str) -> None:
    """An http(s) URL with a host and, if given, a numeric port: a mistyped one is the operator's, refused, not the
    server failing (delta 2, Exec NIT-1)."""
    parts = urllib.parse.urlsplit(endpoint)
    try:
        port_ok = parts.port is None or parts.port > 0
    except ValueError:
        port_ok = False  # urlsplit's word for a port that isn't a number: refused just below
    if parts.scheme not in ("http", "https") or not parts.hostname or not port_ok:
        raise ReplayRefused(f"--endpoint is an http(s) URL with a host and a numeric port, not {endpoint!r}")


def _checked(args: argparse.Namespace) -> tuple[list[dict[str, Any]], Setting, host.Connection, str]:
    if not 0 < args.timeout_s < float("inf"):  # nan fails both sides (delta 4, NIT 4)
        raise ReplayRefused(f"--timeout-s is a finite number of seconds above 0, not {args.timeout_s}")
    if not args.run.is_file():
        raise ReplayRefused(f"there is no run file {args.run}")
    _check_endpoint(args.endpoint)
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
    except CallFailed as exc:  # the connection turns every fault of its own into this (host._server_io, D3-2)
        print(f"replay: the server failed: {exc}", file=sys.stderr)
        return 3
    except OSError as exc:  # never the server's, which host.Connection raises as CallFailed: a local file (W2-2)
        print(f"replay: refused: a local file: {exc}", file=sys.stderr)
        return 2
    for m in found:
        print(f"replay: {m.prompt_id} attempt {m.attempt}: {m.field} ({m.source}): {m.recorded!r}, now {m.replayed!r}")
    verdict = "identical" if not found else f"{len(found)} mismatches: the build stops (brief §6)"
    print(f"replay: {len(samples)} samples of {args.run.name} at {REPLAYED} ({build}): {verdict}")
    return 0 if not found else 1


if __name__ == "__main__":
    sys.exit(main())
