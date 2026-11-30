"""Builders shared by stage 1b's tests: replies in r0 and r1, and a scripted fake model. No test calls a model."""

from __future__ import annotations

import json
from collections.abc import Sequence
from typing import Any

import generate
import protocol
from specgen1b import HERE
from specgen1b.arms import ARMS, Arm
from specgen1b.instrument import Instrument, load_instrument
from specgen1b.pack import Pack, read_pack

INST: Instrument = load_instrument()
ARMS_YAML: dict[str, Any] = protocol.load_arms()
PACK_PATH = HERE / "packs" / "pack_01.yaml"


def pack() -> Pack:
    return read_pack(PACK_PATH, INST)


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
