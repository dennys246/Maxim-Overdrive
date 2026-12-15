"""Builders shared by stage 1c's tests: parts lists, r1 and r1p replies, and checked objects. No test calls a model.
Named apart from stage 1b's ``_support`` so the two test directories can be collected in one run."""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from typing import Any

import protocol
from specgen1b.arms import ARMS, Arm
from specgen1b.check import Checked, check_attempt
from specgen1b.instrument import Instrument, load_instrument
from specgen1c import STAGE1B

INST: Instrument = load_instrument()
PACK_4 = STAGE1B / "packs" / "pack_04.yaml"  # stage 1b's pack, for what stage 1b reads
ARMS_YAML: dict[str, Any] = protocol.load_arms()
B2 = ARMS["B2"]  # r1 with min/max boxes: the simplest r1 form to write by hand


def listed(
    name: str, on: Sequence[str], count: int = 1, function: str = "other", source: str = "named"
) -> dict[str, Any]:
    return {"name": name, "source": source, "count": count, "function": function, "on": list(on)}


def parts_text(*parts: dict[str, Any]) -> str:
    return json.dumps({"format": "parts-1", "parts": list(parts)})


def box(lo: Sequence[int], hi: Sequence[int], part: int, material: str = "wood") -> dict[str, Any]:
    return {"part": part, "kind": "box", "min_cm": list(lo), "max_cm": list(hi), "material": material}


def cyl(c: Sequence[int], r: int, z: Sequence[int], part: int, material: str = "concrete") -> dict[str, Any]:
    return {
        "part": part,
        "kind": "cylinder",
        "center_xy_cm": list(c),
        "radius_cm": r,
        "z_cm": list(z),
        "material": material,
    }


def r1p(*prims: dict[str, Any]) -> str:
    return json.dumps({"format": "r1p", "intent": "a test object", "name": "thing", "primitives": list(prims)})


def plan(name: str, rests_on: Sequence[int | str], function: str = "other") -> dict[str, Any]:
    return {"name": name, "function": function, "rests_on": list(rests_on)}


def r1(parts: Sequence[dict[str, Any]], *prims: dict[str, Any]) -> str:
    return json.dumps(
        {"format": "r1", "intent": "a test", "name": "thing", "parts": list(parts), "primitives": list(prims)}
    )


def checked(content: str, arm: Arm = B2, *, grammar: bool = True, schema: Mapping[str, Any] | None = None) -> Checked:
    return check_attempt(content, None, arm=arm, grammar=grammar, inst=INST, arms_yaml=ARMS_YAML, schema=schema)


# A stool: a seat (part 0) on two legs (part 1), all touching, all within budget.
STOOL_LIST = [listed("seat", ["legs"], 1, "seat"), listed("legs", ["floor"], 2, "leg")]
STOOL_PRIMS = [box([0, 0, 30], [40, 40, 34], 0), box([0, 0, 0], [4, 40, 30], 1), box([36, 0, 0], [40, 40, 30], 1)]
