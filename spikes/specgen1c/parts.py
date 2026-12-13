"""The parts list (brief §4, T2): ``parts-1``'s schema, its reader and refusals, and its insertion into r1's plan.

- **Read** (``parts_read``): a truncated reply (cause ``truncated``), or one that isn't a single strict JSON object
  under ``parts-1``'s schema (cause ``form``). The text is parsed by the wire's strict JSON
  (``simcore.protocol.strict_json.decode``: integers below 2**53, finite reals, no repeated key, shallow nesting),
  then held to the full schema on this side, as stage 1b holds a hosted reply (O110), and every name and ``on``
  entry to the whole of the name pattern (JSON Schema's ``pattern`` searches, and ``$`` matches before a final
  newline): under a grammar neither can break, and without one a break is refused, never guessed at.
- **References** (``parts_ref``), causes in the brief's order, the first that holds: a duplicate name, a part named
  ``floor``, "floor" with other entries in an ``on`` (O165a: floor goes alone), an ``on`` entry naming no part, a part
  on itself, a part with no chain to the floor.
- **Budget** (``parts_budget``): more than 12 parts (cause ``parts``), then counts summing past
  ``imagination.Budget``'s primitive limit (cause ``primitives``), read from the engine's default budget; each fault
  carries the count it found and the limit.

A fault carries whole-number indices only (stage 1b's ``Fault``); a part's name, held to r1's part-name pattern, is
looked up by index where a sentence names it (brief §3's one exception). ``insert`` turns an ``r1p`` geometry reply
into r1 by adding the list as its plan parts, read as step 1 reads it, so steps 1 to 5 run unchanged and the plan is
stored once.
"""

from __future__ import annotations

import json
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from typing import Any

import protocol  # stage 1's, read-only
from specgen1b.faults import Fault
from specgen1b.instrument import load_instrument
from specgen1b.pack import R1_KEY_ORDER
from specgen1b.reply import R1, breaks_schema
from specgen1b.strict import FileRefused, exact_keys, read_yaml_mapping, version

from simcore.core.imagination import DEFAULT_BUDGET
from simcore.core.refusals import Refused
from simcore.protocol.strict_json import decode
from specgen1c import HERE

FORMATS = HERE / "formats.yaml"
PACK_5 = HERE / "packs" / "pack_05.yaml"  # stage 1c's pack (O165), whose r1_h3 parts_1's copies are held to
PARTS_1, R1P = "parts-1", "r1p"
FLOOR = "floor"
LIST_STEP = 0  # before any geometry: stage 1b's steps are 1 to 5, so a list fault sorts first
MAX_PARTS = 12  # brief §4
MAX_PRIMITIVES = DEFAULT_BUDGET.max_primitives  # brief §4: imagination.Budget's limit, read from the engine
MAX_LIST_BYTES = 1 << 20  # the wire's decoder needs a cap: 16 parts of short fields are under 2 KB, so none meets it


@dataclass(frozen=True)
class ListedPart:
    name: str
    source: str  # "named" or "implied": recorded, never enforced (brief §4)
    count: int
    function: str
    on: tuple[str, ...]  # part names, or ("floor",)


@dataclass(frozen=True)
class PartsList:
    parts: tuple[ListedPart, ...]

    def names(self) -> tuple[str, ...]:
        return tuple(p.name for p in self.parts)


def _schema_at(schema: Mapping[str, Any], *path: str | int) -> Any:
    node: Any = schema
    for key in path:
        node = node[key]
    return node


_NAME = ("properties", "parts", "items", "properties", "name", "pattern")
_ON = ("properties", "parts", "items", "properties", "on", "anyOf", 1)
# Each copied value, where parts-1 holds it and where pack 5's r1_h3 holds its owner (the function list's owner is
# the instrument, checked apart).
_COPIES = {
    "a part name's pattern": (_NAME, _NAME),
    "an on entry's pattern": ((*_ON, "items", "pattern"), _NAME),
    "the parts cap": (("properties", "parts", "maxItems"), ("properties", "parts", "maxItems")),
    "an on list's cap": ((*_ON, "maxItems"), ("properties", "parts", "items", "properties", "rests_on", "maxItems")),
}
_FUNCTIONS = ("properties", "parts", "items", "properties", "function", "enum")


def _copies(schema: Mapping[str, Any], owners: Mapping[str, Any]) -> list[tuple[str, Any, Any]]:
    return [(what, _schema_at(schema, *here), owners[what]) for what, (here, _) in _COPIES.items()]


def read_formats(path: Path, pack_path: Path = PACK_5) -> dict[str, Any]:
    """``formats.yaml``: version 1, and ``parts_1``'s copied values equal to their owners' (pack 5's r1_h3, and the
    instrument's function list). A file of another shape, this one or the pack, is refused by name, never a
    traceback."""
    raw = read_yaml_mapping(path)
    exact_keys(raw, {"version", "parts_1"}, path.name)
    version(raw, 1, path.name)
    schema = raw["parts_1"]
    owners = _pack_owners(pack_path)
    try:
        copies, functions = _copies(schema, owners), tuple(_schema_at(schema, *_FUNCTIONS))
    except (KeyError, IndexError, TypeError) as exc:
        raise FileRefused(f"{path.name}: parts_1 isn't the schema this code reads ({type(exc).__name__})") from exc
    for what, here, owner in copies:
        if here != owner:
            raise FileRefused(f"{path.name}: {what} must be {pack_path.name}'s, {owner!r}, not {here!r}")
    if functions != load_instrument().functions:
        raise FileRefused(f"{path.name}: parts_1's function enum isn't stage 1b's instrument list")
    return dict(schema)


def _pack_owners(pack_path: Path) -> dict[str, Any]:
    """The values ``parts_1``'s copies are held to, each read from the pack's ``schemas.r1_h3``; a pack without them
    is refused by its own name."""
    try:
        r1_h3 = read_yaml_mapping(pack_path)["schemas"]["r1_h3"]
        return {what: _schema_at(r1_h3, *there) for what, (_, there) in _COPIES.items()}
    except (KeyError, IndexError, TypeError) as exc:
        raise FileRefused(
            f"{pack_path.name}: r1_h3 isn't the schema parts_1's copies are read from ({type(exc).__name__})"
        ) from exc


@cache
def parts_schema() -> dict[str, Any]:
    return read_formats(FORMATS)


def _fault(code: str, cause: str, **at: int) -> Fault:
    return Fault(LIST_STEP, code, cause, tuple(at.items()))


def _whole_names(obj: Mapping[str, Any], schema: Mapping[str, Any]) -> bool:
    """Every name and ``on`` entry is the whole of the name pattern ("floor" is one), not a search's match."""
    pattern = _schema_at(schema, *_NAME)
    texts = [t for p in obj["parts"] for t in (p["name"], *p["on"])]
    return all(re.fullmatch(pattern, t) is not None for t in texts)


def read_parts(content: str, finish: str | None, schema: Mapping[str, Any]) -> PartsList | Fault:
    """``parts_read``, or the list as written. ``finish`` is "length" for a truncated reply or a context overflow."""
    if finish == "length":
        return _fault("parts_read", "truncated")
    try:
        obj = decode(content, max_bytes=MAX_LIST_BYTES)
    except Refused:  # the wire's decoder refuses every text that isn't strict JSON, never raising anything else
        return _fault("parts_read", "form")
    if not isinstance(obj, dict) or breaks_schema(content, obj, schema, grammar=False):
        return _fault("parts_read", "form")
    if not _whole_names(obj, schema):
        return _fault("parts_read", "form")
    parts = tuple(ListedPart(p["name"], p["source"], p["count"], p["function"], tuple(p["on"])) for p in obj["parts"])
    return PartsList(parts)


def _duplicate_name(parts: Sequence[ListedPart]) -> Fault | None:
    for p, part in enumerate(parts):
        earlier = [q for q in range(p) if parts[q].name == part.name]
        if earlier:
            return _fault("parts_ref", "duplicate_name", part=p, other=earlier[0])
    return None


def _floor_name(parts: Sequence[ListedPart]) -> Fault | None:
    for p, part in enumerate(parts):
        if part.name == FLOOR:
            return _fault("parts_ref", "floor_name", part=p)
    return None


def _on_floor_mixed(parts: Sequence[ListedPart]) -> Fault | None:
    """ "floor" with other entries, part names or a second "floor": the floor goes alone, as ``["floor"]`` (the
    prompt review's A11)."""
    for p, part in enumerate(parts):
        if FLOOR in part.on and part.on != (FLOOR,):
            return _fault("parts_ref", "on_floor_mixed", part=p, entry=part.on.index(FLOOR))
    return None


def _on_unknown(parts: Sequence[ListedPart]) -> Fault | None:
    """An entry naming no part (``["floor"]`` alone is the floor, and floor beside names is refused before this)."""
    names = [part.name for part in parts]
    for p, part in enumerate(parts):
        if part.on == (FLOOR,):
            continue
        for e, target in enumerate(part.on):
            if target not in names:
                return _fault("parts_ref", "on_unknown", part=p, entry=e)
    return None


def _on_self(parts: Sequence[ListedPart]) -> Fault | None:
    for p, part in enumerate(parts):
        if part.name in part.on:
            return _fault("parts_ref", "on_self", part=p)
    return None


def _no_chain(parts: Sequence[ListedPart]) -> Fault | None:
    """A part from which no chain of ``on`` entries reaches the floor (names are unique and known here)."""
    index = {part.name: p for p, part in enumerate(parts)}
    grounded = [part.on == (FLOOR,) for part in parts]
    changed = True
    while changed:
        changed = False
        for p, part in enumerate(parts):
            if not grounded[p] and any(grounded[index[t]] for t in part.on):
                grounded[p] = changed = True
    for p in range(len(parts)):
        if not grounded[p]:
            return _fault("parts_ref", "no_chain", part=p)
    return None


PARTS_REF_CAUSES = (_duplicate_name, _floor_name, _on_floor_mixed, _on_unknown, _on_self, _no_chain)


def parts_ref(parts: Sequence[ListedPart]) -> Fault | None:
    """The first cause that holds, in ``PARTS_REF_CAUSES``' order (the brief's)."""
    for cause in PARTS_REF_CAUSES:
        found = cause(parts)
        if found is not None:
            return found
    return None


def parts_budget(parts: Sequence[ListedPart], max_primitives: int = MAX_PRIMITIVES) -> Fault | None:
    if len(parts) > MAX_PARTS:
        return _fault("parts_budget", "parts", count=len(parts), limit=MAX_PARTS)
    total = sum(p.count for p in parts)
    if total > max_primitives:
        return _fault("parts_budget", "primitives", count=total, limit=max_primitives)
    return None


def judge_list(
    content: str, finish: str | None, schema: Mapping[str, Any] | None = None
) -> tuple[PartsList | None, PartsList | Fault]:
    """One list call: the list as written (None when it didn't read) and its verdict, read, then references, then
    the budget, the first fault ending the checks. The list as written is what a fault's sentence names parts from
    (``feedback.list_message``)."""
    read = read_parts(content, finish, parts_schema() if schema is None else schema)
    if isinstance(read, Fault):
        return None, read
    return read, parts_ref(read.parts) or parts_budget(read.parts) or read


def check_list(content: str, finish: str | None, schema: Mapping[str, Any] | None = None) -> PartsList | Fault:
    """One list call's verdict (``judge_list``'s)."""
    return judge_list(content, finish, schema)[1]


def plan_parts(listed: PartsList) -> list[dict[str, Any]]:
    """The list as r1's plan parts, each ``on`` resolved to plan indices (a list that passed ``parts_ref``)."""
    index = {part.name: p for p, part in enumerate(listed.parts)}
    return [
        {
            "name": part.name,
            "function": part.function,
            "rests_on": [FLOOR] if part.on == (FLOOR,) else [index[t] for t in part.on],
        }
        for part in listed.parts
    ]


def _repeats_a_key(content: str, reply: Mapping[str, Any]) -> bool:
    """Stage 1b's own rule for a whole-reply object (O110): ``breaks_schema`` under a grammar is the schema's verdict
    or a repeated key, so with an empty schema, which nothing breaks, it is the repeated key alone."""
    return breaks_schema(content, reply, {}, grammar=True)


def insert(content: str, listed: PartsList, *, grammar: bool) -> str:
    """The r1 text steps 1 to 5 read, from an ``r1p`` geometry reply, parsed as step 1 parses it (``reply.read``:
    the whole reply under a grammar, else A0's first object after fences).

    - A reply that doesn't parse is passed on as it is, for step 1 to refuse with the same parser.
    - One whose ``format`` isn't "r1p", or that writes ``parts`` of its own, loses those ``parts`` and so fails step
      2 as ``plan_form`` (or, hosted, r1's schema): a model's own plan never enters (brief §4: the plan is the list).
    - Under a grammar, an ``r1p`` reply that repeats a key is passed on as it is: rewriting it would keep only the
      last of the key, so a hosted whole-reply object's repeat would never reach step 1's refusal. Locally (no hosted
      schema) it reads as ``r1p``, never r1, and fails step 2 as ``plan_form``; llama.cpp's grammar can't emit one.
    - ``grammar`` is whether the call decoded under a grammar, the same value step 1's ``check_attempt`` is given.
    - Any other ``r1p`` reply gets the list as its plan and is otherwise kept as written, a missing or extra key
      included, so steps 1 to 5 judge its form as they judge r1's.
    """
    try:
        reply = protocol.parse_reply(content, "A3" if grammar else "A0")
    except ValueError:  # an integer past Python's digit limit, as stage 1b's step 1 reads it: left for step 1
        return content
    if reply is None:
        return content
    if reply.get("format") != R1P or "parts" in reply:
        return json.dumps({k: v for k, v in reply.items() if k != "parts"})
    if grammar and _repeats_a_key(content, reply):
        return content
    body = {**reply, "format": R1, "parts": plan_parts(listed)}
    order = [k for k in R1_KEY_ORDER if k in body] + [k for k in body if k not in R1_KEY_ORDER]
    return json.dumps({k: body[k] for k in order})
