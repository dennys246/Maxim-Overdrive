"""Stage 1c's call texts (brief §4, §5; O165): ``texts_05.yaml`` beside pack 5, and the messages built from them.

The file adds only what stage 1b's pack has no place for: the list call (its system text and examples), the slots T2's
geometry call and a round put in place of an arm's own, the round's goal and headings, and ``done-1``. Everything
else is pack 5's (``pack_05.yaml``, read by stage 1b's own reader), so every call states a rule in the same words.

The reader holds the file to pack 5:
- its ``pack`` is pack 5's number, and its slot overrides name only slots pack 5 has;
- the list call's examples are pack 5's four prompts in order, each a list that passes the list check, whose names,
  functions and ``on`` are that example's plan and whose counts are its built primitives;
- the ``r1p`` and ``round-1`` schemas are derived from pack 5's ``r1_h3`` and ``parts-1``, never written, so neither
  can drift from what steps 1 to 5 and the list check read.

A file of another shape is refused (``FileRefused``), never a traceback.
"""

from __future__ import annotations

import copy
import hashlib
import string
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import generate  # stage 1's, read-only: compact JSON, as stage 1b's examples go in
from specgen1b.arms import Arm
from specgen1b.pack import Pack
from specgen1b.strict import FileRefused, exact_keys, read_yaml_mapping, version

from specgen1c import HERE
from specgen1c.feedback import template_fields
from specgen1c.parts import FLOOR, PartsList, check_list, parts_schema, plan_parts

PACKS = HERE / "packs"
TEXTS_5 = PACKS / "texts_05.yaml"
R1P, ROUND_1, DONE_1 = "r1p", "round-1", "done-1"
ROUND_KEY_ORDER = ["format", "parts", "intent", "name", "primitives"]
_KEYS = {"version", "pack", "list_call", "geometry_t2", "round", "done_1"}
_TEMPLATES = {
    "list user_template": {"prompt"},
    "geometry user_template": {"prompt", "parts"},
    "part_line": {"index", "name", "function", "count", "on"},
    "round part_line": {"index", "name", "source", "function", "count", "on"},  # a round shows source (O183)
}
_HEADINGS = {"parts", "object", "view", "history"}


@dataclass(frozen=True)
class Texts:
    number: int
    sha256: str
    list_system: str  # with $functions filled
    list_user: str
    list_examples: tuple[tuple[str, PartsList], ...]  # prompt, its list
    t2_slots: dict[str, str]
    geometry_user: str
    part_line: str
    round_part_line: str  # the round's list line: with source, which a revised list writes back (O183)
    round_slots: dict[str, str]
    round_slots_t2: dict[str, str]
    round_goal: str
    headings: dict[str, str]
    schemas: dict[str, dict[str, Any]]  # r1p, round-1, done-1


def _fields(template: str, what: str) -> set[str]:
    """The names a ``str.format`` template fills, each a plain ``{name}`` (feedback's rule), so what the reader
    accepts is exactly what ``format`` later fills (delta 1, S-b)."""
    try:
        return template_fields(template)
    except ValueError as exc:
        raise FileRefused(f"{what}: {template!r} is not a template of plain {{name}} slots ({exc})") from exc


def _dollars(text: str, allowed: set[str], what: str) -> str:
    """A text ``string.Template`` fills: every ``$`` is a valid placeholder naming one of ``allowed``."""
    template = string.Template(text)
    if not template.is_valid() or not set(template.get_identifiers()) <= allowed:
        raise FileRefused(f"{what}: its $ placeholders must be valid and among {sorted(allowed)}")
    return text


def _text(raw: Mapping[str, Any], key: str, what: str) -> str:
    value = raw[key]
    if not isinstance(value, str) or not value.strip():
        raise FileRefused(f"{what}: {key} must be text")
    return value


def _slots(raw: object, pack: Pack, what: str) -> dict[str, str]:
    if not isinstance(raw, dict) or not all(isinstance(v, str) for v in raw.values()):
        raise FileRefused(f"{what}: maps slot names to their texts")
    unknown = set(raw) - set(pack.slots)
    if unknown:
        raise FileRefused(f"{what}: {sorted(unknown)} are no slots of pack {pack.number}")
    return {k: _dollars(v, {"functions"}, f"{what}: {k}") for k, v in raw.items()}


def _template(text: str, key: str, what: str) -> str:
    if _fields(text, what) != _TEMPLATES[key]:
        raise FileRefused(f"{what}: {key} must name exactly {sorted(_TEMPLATES[key])}")
    return text


def _built_counts(example: Mapping[str, Any]) -> list[int]:
    owners = [p["part"] for p in example["primitives"]]
    return [owners.count(i) for i in range(len(example["parts"]))]


def _list_example(raw: object, pack_example: Mapping[str, Any], what: str) -> tuple[str, PartsList]:
    if not isinstance(raw, dict):
        raise FileRefused(f"{what}: each example is a mapping")
    exact_keys(raw, {"prompt", "parts"}, what)
    prompt = pack_example["prompt"]
    if raw["prompt"] != prompt:
        raise FileRefused(f"{what}: the examples are pack 5's prompts, in order; expected {prompt!r}")
    try:
        written = generate.compact({"format": "parts-1", "parts": raw["parts"]})
    except TypeError as exc:  # a YAML value JSON has no form for, such as a date
        raise FileRefused(f"{what}: {prompt}'s list holds a value that isn't JSON: {exc}") from exc
    listed = check_list(written, "stop")
    if not isinstance(listed, PartsList):
        raise FileRefused(f"{what}: {prompt}'s list fails the list check ({listed.code}, {listed.cause})")
    shown = pack_example["r1_h3"]
    if plan_parts(listed) != shown["parts"]:
        raise FileRefused(f"{what}: {prompt}'s list isn't its example's plan (names, functions, on)")
    if [p.count for p in listed.parts] != _built_counts(shown):
        raise FileRefused(f"{what}: {prompt}'s counts aren't its example's built primitives")
    return prompt, listed


def _list_call(raw: object, pack: Pack, what: str) -> tuple[str, str, tuple[tuple[str, PartsList], ...]]:
    if not isinstance(raw, dict):
        raise FileRefused(f"{what}: list_call is a mapping")
    exact_keys(raw, {"system", "user_template", "examples"}, what)
    system = _dollars(_text(raw, "system", what), {"functions"}, f"{what}: system")
    if "functions" not in string.Template(system).get_identifiers():
        raise FileRefused(f"{what}: the list call's system text must name $functions, the instrument's list")
    user = _template(_text(raw, "user_template", what), "list user_template", what)
    examples = raw["examples"]
    if not isinstance(examples, list) or len(examples) != len(pack.examples):
        raise FileRefused(f"{what}: one list per pack example ({len(pack.examples)})")
    found = tuple(_list_example(e, p, f"{what}: examples") for e, p in zip(examples, pack.examples, strict=True))
    filled = string.Template(system).substitute(functions=", ".join(pack.functions))
    return filled, user, found


def r1p_schema(pack: Pack) -> dict[str, Any]:
    """``r1p``: pack 5's ``r1_h3`` without ``parts``, its format "r1p" (brief §4)."""
    schema = copy.deepcopy(pack.schemas["r1_h3"])
    del schema["properties"]["parts"]
    schema["properties"]["format"] = {"const": R1P}
    schema["required"] = [k for k in schema["required"] if k != "parts"]
    return schema


def round_schema(pack: Pack) -> dict[str, Any]:
    """``round-1``: a revised ``parts-1`` list, then the ``r1p`` object built from it (brief §5, O165)."""
    r1p = r1p_schema(pack)["properties"]
    props = {
        "format": {"const": ROUND_1},
        "parts": copy.deepcopy(parts_schema()["properties"]["parts"]),
        "intent": r1p["intent"],
        "name": r1p["name"],
        "primitives": r1p["primitives"],
    }
    return {"type": "object", "additionalProperties": False, "required": list(ROUND_KEY_ORDER), "properties": props}


def _done(raw: object, what: str) -> dict[str, Any]:
    expected = {
        "type": "object",
        "additionalProperties": False,
        "required": ["format"],
        "properties": {"format": {"const": DONE_1}},
    }
    if raw != expected:
        raise FileRefused(f"{what}: done_1 must be {expected}")
    return expected


def _round(raw: object, pack: Pack, what: str) -> tuple[dict[str, str], dict[str, str], str, dict[str, str], str]:
    if not isinstance(raw, dict):
        raise FileRefused(f"{what}: round is a mapping")
    exact_keys(raw, {"slots", "slots_t2", "part_line", "goal", "headings"}, what)
    headings = raw["headings"]
    if (
        not isinstance(headings, dict)
        or set(headings) != _HEADINGS
        or not all(isinstance(v, str) for v in headings.values())
    ):
        raise FileRefused(f"{what}: headings are text for exactly {sorted(_HEADINGS)}")
    slots = _slots(raw["slots"], pack, f"{what}: slots")
    slots_t2 = _slots(raw["slots_t2"], pack, f"{what}: slots_t2")
    part_line = _template(_text(raw, "part_line", what), "round part_line", what)
    return slots, slots_t2, _text(raw, "goal", what), dict(headings), part_line


def read_texts(path: Path, pack: Pack) -> Texts:
    raw = read_yaml_mapping(path)
    exact_keys(raw, _KEYS, path.name)
    version(raw, 1, path.name)
    if raw["pack"] != pack.number:
        raise FileRefused(f"{path.name}: written for pack {raw['pack']!r}, read beside pack {pack.number}")
    list_system, list_user, examples = _list_call(raw["list_call"], pack, f"{path.name}: list_call")
    geo = raw["geometry_t2"]
    if not isinstance(geo, dict):
        raise FileRefused(f"{path.name}: geometry_t2 is a mapping")
    exact_keys(geo, {"slots", "user_template", "part_line"}, f"{path.name}: geometry_t2")
    t2_slots = _slots(geo["slots"], pack, f"{path.name}: geometry_t2 slots")
    geometry_user = _template(_text(geo, "user_template", path.name), "geometry user_template", path.name)
    part_line = _template(_text(geo, "part_line", path.name), "part_line", path.name)
    round_slots, round_slots_t2, goal, headings, round_part_line = _round(raw["round"], pack, f"{path.name}: round")
    schemas = {R1P: r1p_schema(pack), ROUND_1: round_schema(pack), DONE_1: _done(raw["done_1"], path.name)}
    return Texts(
        number=pack.number,
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        list_system=list_system,
        list_user=list_user,
        list_examples=examples,
        t2_slots=t2_slots,
        geometry_user=geometry_user,
        part_line=part_line,
        round_part_line=round_part_line,
        round_slots=round_slots,
        round_slots_t2={**t2_slots, **round_slots_t2},
        round_goal=goal,
        headings=headings,
        schemas=schemas,
    )


# --- the texts each call sends ---------------------------------------------------------------------------------------


def instructions(pack: Pack, arm: Arm, slots: Mapping[str, str]) -> str:
    """Pack 5's text for the arm, with ``slots`` in place of the arm's own (the arm's deltas, then these)."""
    filled = dict(pack.slots)
    for h in arm.hypotheses:
        filled.update(pack.deltas[h])
    filled.update(slots)
    text = string.Template(pack.common).substitute(filled)
    return string.Template(text).substitute(functions=", ".join(pack.functions))


def geometry_instructions(pack: Pack, texts: Texts, arm: Arm, *, t2: bool) -> str:
    return instructions(pack, arm, texts.t2_slots if t2 else {})


def round_instructions(pack: Pack, texts: Texts, arm: Arm, *, t2: bool) -> str:
    """The geometry call's rules in its own words, the round's slots in place, then the round's goal (brief §5)."""
    rules = instructions(pack, arm, texts.round_slots_t2 if t2 else texts.round_slots).rstrip()
    return rules + "\n\n" + texts.round_goal


def numbered(listed: PartsList, part_line: str) -> str:
    """The list one line per part, numbered from 0 (prompt review S-10), in ``part_line``: the geometry call's
    (``Texts.part_line``) or a round's (``Texts.round_part_line``, which shows ``source``, O183)."""
    lines = []
    for i, p in enumerate(listed.parts):
        on = FLOOR if p.on == (FLOOR,) else ", ".join(p.on)
        line = part_line.format(index=i, name=p.name, source=p.source, function=p.function, count=p.count, on=on)
        lines.append(line)
    return "\n".join(lines)


def parts_reply(listed: PartsList) -> str:
    parts = [
        {"name": p.name, "source": p.source, "count": p.count, "function": p.function, "on": list(p.on)}
        for p in listed.parts
    ]
    return generate.compact({"format": "parts-1", "parts": parts})


def list_messages(texts: Texts, prompt: str) -> list[dict[str, str]]:
    """The list call: its system text, the four examples as user and assistant turns, then the prompt."""
    messages = [{"role": "system", "content": texts.list_system}]
    for ex_prompt, listed in texts.list_examples:
        messages.append({"role": "user", "content": texts.list_user.format(prompt=ex_prompt)})
        messages.append({"role": "assistant", "content": parts_reply(listed)})
    messages.append({"role": "user", "content": texts.list_user.format(prompt=prompt)})
    return messages


def _as_r1p(example: Mapping[str, Any]) -> dict[str, Any]:
    return {"format": R1P, **{k: v for k, v in example.items() if k not in ("format", "parts")}}


def geometry_messages(pack: Pack, texts: Texts, arm: Arm, prompt: str, listed: PartsList) -> list[dict[str, str]]:
    """T2's geometry call: pack 5's instructions with T2's slots, each example's list and its object in ``r1p``,
    then the prompt with its list. Each example's list is the one ``texts.list_examples`` holds for it."""
    messages = [{"role": "system", "content": geometry_instructions(pack, texts, arm, t2=True)}]
    for ex, (_, ex_list) in zip(pack.examples, texts.list_examples, strict=True):
        user = texts.geometry_user.format(prompt=ex["prompt"], parts=numbered(ex_list, texts.part_line))
        messages.append({"role": "user", "content": user})
        messages.append({"role": "assistant", "content": generate.compact(_as_r1p(ex["r1_h3"]))})
    messages.append(
        {"role": "user", "content": texts.geometry_user.format(prompt=prompt, parts=numbered(listed, texts.part_line))}
    )
    return messages
