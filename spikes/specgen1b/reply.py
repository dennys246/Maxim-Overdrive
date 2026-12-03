"""Steps 1 and 2 (brief §4): read a reply, then convert it to the r0 spec stage 1's protocol hands ``place``.

- **Read:** truncation, then the parse, as stage 1's protocol (``protocol.parse_reply``): a grammar arm's whole reply
  is the object; C2 without schema-constrained output is parsed as A0 (brief §6).
- **Convert:** r1's plan is taken off (``format``, ``parts``, each primitive's ``part``), an H3 box's ``at_cm`` and
  ``size_cm`` become ``min_cm`` and ``max_cm`` exactly, in whole centimetres, before stage 1's ``v / 100``; then any
  primitive reaching past ``reach_cm`` on an axis, a cylinder's centre plus its radius included, is ``out_of_range``
  (W5, delta 1 D11). The reach check applies to every B arm, B0 included (owner, 2026-11-30, O103), so B0 and B1
  differ only by the plan. Stage 1's ``protocol.convert`` is unchanged and does the rest (W4).

A malformed plan can't pass r1's grammar; without one (C2) it is ``plan_form``, a code of this loop's own, naming no
index. A value beyond the coordinate domain (``subcell_solids.md`` §2.1's ``coordinate_limit_um``) is ``out_of_range``,
cause ``domain``, before anything converts it, so no reply can overflow a check (build round 1, TB1).
"""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import jsonschema
import protocol  # stage 1's, read-only

from specgen1b.faults import CONVERT, READ, Fault

R0, R1 = "r0", "r1"
DECLINED = "declined"  # a hosted model's safety decline, C2 only (O110): never a world refusal (protocol.REFUSED)
# r1's grammar can't emit 20.0 for an integer, but JSON Schema's own type check counts it one: held to ints here.
_STRICT = jsonschema.validators.extend(
    jsonschema.Draft202012Validator,
    type_checker=jsonschema.Draft202012Validator.TYPE_CHECKER.redefine(
        "integer", lambda _, v: isinstance(v, int) and not isinstance(v, bool)
    ),
)
PLAN_FORM = "plan_form"  # step 2's own code for an r1 plan outside r1's form; never a RefusalCode (round 1, BB4)
_CM_KEYS = ("min_cm", "max_cm", "at_cm", "size_cm", "center_xy_cm", "radius_cm", "z_cm")
_PLAN_PART_KEYS = {"name", "function", "rests_on"}


@dataclass(frozen=True)
class PlanPart:
    """One entry of r1's ``parts``: its name (for the model and the labeller only), its function and what it rests
    on, each a plan index or "floor"."""

    name: str
    function: str
    rests_on: tuple[int | str, ...]


@dataclass(frozen=True)
class Converted:
    """Step 2's result: the r0 spec for ``place``, and for r1 the plan and each primitive's plan index."""

    spec: dict[str, Any]
    plan: tuple[PlanPart, ...] | None
    owners: tuple[int, ...] | None


def read(
    content: str, finish: str | None, *, grammar: bool, schema: Mapping[str, Any] | None = None
) -> tuple[str | None, dict[str, Any] | None]:
    """Step 1: (the class it ended in, or None) and the parsed reply. ``schema`` is given for a hosted arm only (C2),
    whose provider can't enforce the arm's schema: its decline is its own class, and a reply that breaks the full
    schema, or repeats a key, is a parse failure, as r1's grammar would have made it impossible (O110)."""
    if finish == "length":
        return protocol.TRUNCATED, None
    if finish == "refusal" and schema is not None:
        return DECLINED, None
    try:
        reply = protocol.parse_reply(content, "A3" if grammar else "A0")
    except ValueError:  # an integer past Python's 4,300-digit limit: the parse fails, as any unreadable reply does
        reply = None
    if reply is None or (schema is not None and breaks_schema(content, reply, schema, grammar=grammar)):
        return protocol.PARSE_FAILURE, None
    return None, reply


def breaks_schema(content: str, reply: object, schema: Mapping[str, Any], *, grammar: bool) -> bool:
    """Whether a hosted reply breaks the arm's full schema (O110), by the reference validator with integers held to
    JSON integers, or (a whole-reply object, as under a grammar) repeats a key, which r1's grammar can't emit."""
    if next(_STRICT(dict(schema)).iter_errors(reply), None) is not None:
        return True
    return grammar and _repeats(content)


def _repeats(content: str) -> bool:
    seen: list[bool] = []

    def pairs(items: list[tuple[str, Any]]) -> dict[str, Any]:
        seen.append(len({k for k, _ in items}) != len(items))
        return dict(items)

    json.loads(content, object_pairs_hook=pairs)  # it parsed as one object above, so it parses here
    return any(seen)


def parse_fault() -> Fault:
    return Fault(READ, protocol.PARSE_FAILURE)


def _whole(v: object) -> bool:
    return type(v) is int


def _whole_list(v: object, n: int) -> bool:
    return isinstance(v, list) and len(v) == n and all(_whole(x) for x in v)


def _plan(reply: Mapping[str, Any], functions: Sequence[str]) -> tuple[PlanPart, ...] | None:
    """r1's ``parts`` read as plan parts, or None when it isn't r1's shape."""
    parts = reply.get("parts")
    if reply.get("format") != R1 or not isinstance(parts, list) or not parts:
        return None
    plan = []
    for p in parts:
        if not isinstance(p, dict) or set(p) != _PLAN_PART_KEYS:
            return None
        name, function, rests_on = p["name"], p["function"], p["rests_on"]
        if not isinstance(name, str) or function not in functions or not isinstance(rests_on, list) or not rests_on:
            return None
        if not all(_whole(r) or r == "floor" for r in rests_on):
            return None
        plan.append(PlanPart(name, function, tuple(rests_on)))
    return tuple(plan)


def _owners(primitives: object) -> tuple[int, ...] | None:
    if not isinstance(primitives, list):
        return None
    owners = []
    for p in primitives:
        if not isinstance(p, dict) or not _whole(p.get("part")):
            return None
        owners.append(p["part"])
    return tuple(owners)


def _corner_and_size(p: Mapping[str, Any]) -> dict[str, Any]:
    """An H3 box with whole-centimetre ``at_cm`` and ``size_cm`` as r0's ``min_cm``, ``max_cm``; anything else as
    written, for ``place`` to judge (``at_cm`` is a key it doesn't know)."""
    if p.get("kind") != "box" or not (_whole_list(p.get("at_cm"), 3) and _whole_list(p.get("size_cm"), 3)):
        return dict(p)
    out = {k: v for k, v in p.items() if k not in ("at_cm", "size_cm")}
    at, size = p["at_cm"], p["size_cm"]
    out["min_cm"] = list(at)
    out["max_cm"] = [a + s for a, s in zip(at, size, strict=True)]  # whole centimetres, so exact
    return out


def _reach_cm(p: Mapping[str, Any]) -> int | None:
    """How far a whole-centimetre primitive reaches on its farthest axis, or None when it isn't whole centimetres."""
    if p.get("kind") == "box" and _whole_list(p.get("min_cm"), 3) and _whole_list(p.get("max_cm"), 3):
        values: list[int] = [*p["min_cm"], *p["max_cm"]]
        return max(values)
    centre, r, z = p.get("center_xy_cm"), p.get("radius_cm"), p.get("z_cm")
    if p.get("kind") == "cylinder" and isinstance(centre, list) and _whole_list(centre, 2) and isinstance(r, int):
        if not _whole(r):  # a boolean radius isn't whole centimetres (TB9)
            return None
        top = max(z) if isinstance(z, list) and _whole_list(z, 2) else 0
        return max(int(centre[0]) + r, int(centre[1]) + r, int(top))
    return None


def _beyond(p: Mapping[str, Any], limit_cm: int) -> bool:
    """Whether any whole number among the primitive's centimetre values lies beyond the coordinate domain (§2.1):
    checked before anything divides or sums them, so no value can overflow a float on its way to ``place``."""
    values = [p.get(k) for k in _CM_KEYS]
    flat = [x for v in values for x in (v if isinstance(v, list) else [v])]
    return any(isinstance(x, int) and _whole(x) and abs(x) > limit_cm for x in flat)


def _domain_fault(primitives: object, reach_cm: int, limit_cm: int) -> Fault | None:
    """Step 2's refusals of a primitive's place: beyond the coordinate domain, or reaching past ``reach_cm``."""
    for i, p in enumerate(primitives if isinstance(primitives, list) else []):
        if not isinstance(p, dict):
            continue
        if _beyond(p, limit_cm):
            return Fault(CONVERT, "out_of_range", "domain", (("primitive", i),))
        reach = _reach_cm(p)
        if reach is not None and reach > reach_cm:
            return Fault(CONVERT, "out_of_range", "reach", (("primitive", i),))
    return None


def convert(
    reply: Mapping[str, Any],
    *,
    form: str,
    reach_cm: int,
    limit_cm: int,
    functions: Sequence[str],
    arms: Mapping[str, Any],
) -> Converted | Fault:
    """Step 2: the r0 spec stage 1's protocol reads, or the first fault (brief §4: the first refusal ends the
    attempt's checks)."""
    plan = owners = None
    body = dict(reply)
    if form == R1:
        plan, owners = _plan(reply, functions), _owners(reply.get("primitives"))
        if plan is None or owners is None:
            return Fault(CONVERT, PLAN_FORM, "form")
        body = {k: v for k, v in reply.items() if k not in ("format", "parts")}
        body["primitives"] = [
            _corner_and_size({k: v for k, v in p.items() if k != "part"}) for p in reply["primitives"]
        ]
    fault = _domain_fault(body.get("primitives"), reach_cm, limit_cm)
    if fault is not None:
        return fault
    return Converted(protocol.convert(body, arms), plan, owners)
