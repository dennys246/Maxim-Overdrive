"""Builders shared by stage 1b's tests: replies in r0 and r1, and a scripted fake model. No test calls a model."""

from __future__ import annotations

import json
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any

import generate
import protocol
from specgen1b import HERE, prompts, runcell
from specgen1b.arms import ARMS, HOSTED, Arm
from specgen1b.instrument import Instrument, load_instrument
from specgen1b.pack import Pack, read_pack

INST: Instrument = load_instrument()
ARMS_YAML: dict[str, Any] = protocol.load_arms()
PACK_PATH = HERE / "packs" / "pack_01.yaml"
FROZEN_PACK_PATH = HERE / "packs" / "pack_04.yaml"  # the final test's (O107; instrument.yaml final_test)
# Stand-in ids for a sealed test file: possible dev prompts outside slice 2 (the scorer tests' slice), so no test can
# mistake a test run's ids for a slice's (build delta 2, XN5). No test reads the sealed file.
TEST_IDS = [
    p["id"]
    for p in prompts.tuning_pool()
    if p["stratum"] in prompts.POSSIBLE and p["id"] not in prompts.slice_ids(2, INST)
][:20]


def pack() -> Pack:
    return read_pack(PACK_PATH, INST)


def pack_for(split: str) -> Pack:
    """The pack a run of this split is on in the fixtures: the frozen one at the final test (O107), else pack 1."""
    return read_pack(FROZEN_PACK_PATH, INST) if split == "test" else pack()


def box(lo: Sequence[int], hi: Sequence[int], material: str = "wood", part: int | None = None) -> dict[str, Any]:
    p: dict[str, Any] = {} if part is None else {"part": part}
    return {**p, "kind": "box", "min_cm": list(lo), "max_cm": list(hi), "material": material}


def corner(at: Sequence[int], size: Sequence[int], part: int, material: str = "wood") -> dict[str, Any]:
    return {"part": part, "kind": "box", "at_cm": list(at), "size_cm": list(size), "material": material}


def cyl(
    c: Sequence[int], r: int, z: Sequence[int], material: str = "concrete", part: int | None = None
) -> dict[str, Any]:
    p: dict[str, Any] = {} if part is None else {"part": part}
    return {**p, "kind": "cylinder", "center_xy_cm": list(c), "radius_cm": r, "z_cm": list(z), "material": material}


def part(name: str, rests_on: Sequence[int | str], function: str = "other") -> dict[str, Any]:
    return {"name": name, "function": function, "rests_on": list(rests_on)}


def r0(*prims: dict[str, Any], name: str = "thing") -> str:
    return json.dumps({"intent": "a test object", "name": name, "primitives": list(prims)})


def r1(parts: Sequence[dict[str, Any]], *prims: dict[str, Any], name: str = "thing", intent: str = "a test") -> str:
    return json.dumps({"format": "r1", "intent": intent, "name": name, "parts": list(parts), "primitives": list(prims)})


# A stool: a seat (part 0) on two legs (part 1), all touching, all within budget.
STOOL_PARTS = [part("seat", [1], "seat"), part("legs", ["floor"], "leg")]
STOOL = [
    box([0, 0, 30], [40, 40, 34], part=0),
    box([0, 0, 0], [4, 40, 30], part=1),
    box([36, 0, 0], [40, 40, 30], part=1),
]


def arm(name: str) -> Arm:
    return ARMS[name]


class FakeModel:
    """Answers each request with the next scripted reply, recording every request body it was sent."""

    def __init__(self, replies: Sequence[str | generate.Reply]) -> None:
        self.replies = list(replies)
        self.bodies: list[dict[str, Any]] = []

    def __call__(self, body: dict[str, Any]) -> tuple[generate.Reply, float | None]:
        self.bodies.append(body)
        r = self.replies.pop(0)
        return (r if isinstance(r, generate.Reply) else generate.Reply(r, "stop", 0, 100, 50)), None


OVERLAP = r1(
    [part("a", ["floor"]), part("b", [0])], box([0, 0, 0], [20, 20, 20], part=0), box([0, 0, 15], [20, 20, 40], part=1)
)
CLEAN = r1(
    [part("a", ["floor"]), part("b", [0])], box([0, 0, 0], [20, 20, 20], part=0), box([0, 0, 20], [20, 20, 40], part=1)
)
HEAVY = r1([part("block", ["floor"])], box([0, 0, 0], [100, 100, 100], "concrete", part=0))


# A run's record of the tree it ran on, and the same tree as provenance.engine() reports it: the two agree, so a run
# made on PROV scores on NOW without drift (build round 1, DB2).
PROV: dict[str, Any] = {  # what provenance.provenance() reads from a frozen tree, stood in for here
    "frozen": {"stage1": {"arms.yaml": "a"}, "stage1b": {"check.py": "b", "prompts_test": "c"}},
    "simcore_commit": "0" * 40,
    "src_tree": "1" * 40,
    "spike_tree": {"stage1": "2", "stage1b": "3"},
    "lockfile": {"name": "py3.12.txt", "sha256": "4"},
    "data_sha256": {"materials/core.yaml": "5", "world/actions.yaml": "6"},
}
MODEL = {"id": "S", "repo": "r", "revision": "v", "file": "f", "weights_sha256": "w", "weights_measured": True}
PROMPTS = [
    {"id": "f01", "stratum": "furniture", "text": "a box"},
    {"id": "f02", "stratum": "furniture", "text": "a crate"},
]


def head(
    arm: str = "B2", *, model: str | None = None, run_set: tuple[str, str, int | None] | None = None, **over: Any
) -> dict[str, Any]:
    """A run header as ``runcell.header`` writes it, on ``PROV``'s stand-in tree: iteration 1's tuning run unless told,
    its prompts the ones its kind samples (``TEST_IDS`` for a test run), a test run on the frozen pack, and C2 on its
    hosted model unless told."""
    what, split, iteration = run_set or (("a3-rerun", "dev", None) if arm == "A3" else ("b-arms", "tuning", 1))
    p = pack_for(split)
    model = model or (INST.final_test["c2_model"] if arm in HOSTED else "S")
    ids = TEST_IDS if split == "test" else prompts.run_ids(what, iteration, INST, prompts.tuning_pool())
    h = runcell.header(
        PROV,
        run={"what": what, "split": split, "iteration": iteration},
        pack=None if arm == "A3" else p,
        arm=arm,
        model={**MODEL, "id": model},
        runtime="b10621-c1d0e7a00",
        machine="test",
        prompt_source={"source": "slice", "sha256": "x", "ids": ids},
        schema=ARMS_YAML["schema"] if arm == "A3" else p.schema(ARMS[arm]),
        inst=INST,
        arms_yaml=ARMS_YAML,
    )
    h.update(over)
    return h


NOW: dict[str, Any] = {
    "src_tree": PROV["src_tree"],
    "lockfile": PROV["lockfile"],
    "data_sha256": PROV["data_sha256"],
    "stage1_tree": PROV["spike_tree"]["stage1"],
}


# --- C2's API, stood in (no test calls a model: plan §7) ---------------------------------------------------------

C2_MODEL = INST.final_test["c2_model"]


@dataclass
class Usage:
    input_tokens: int = 3000
    output_tokens: int = 2000
    cache_creation_input_tokens: int | None = None
    cache_read_input_tokens: int | None = None


@dataclass
class Block:
    type: str
    text: str = ""


@dataclass
class Message:
    """One API message: a thinking block (hidden, as the API returns it) and the reply's text."""

    text: str = ""
    model: str = C2_MODEL
    stop_reason: str | None = "end_turn"
    usage: Usage = field(default_factory=Usage)

    @property
    def content(self) -> list[Block]:
        return [Block("thinking"), Block("text", self.text)]


@dataclass
class Raw:
    message: Message
    retries_taken: int = 0

    def parse(self) -> Message:
        return self.message


class FakeAPI:
    """The SDK client's ``messages.with_raw_response.create``: the next scripted message, every request kept."""

    def __init__(self, replies: Sequence[Message | Raw]) -> None:
        self.replies, self.requests = list(replies), list[dict[str, Any]]()
        self.messages = self
        self.with_raw_response = self

    def create(self, **request: Any) -> Raw:
        self.requests.append(request)
        r = self.replies.pop(0)
        return r if isinstance(r, Raw) else Raw(r)
