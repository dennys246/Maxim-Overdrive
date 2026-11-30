"""A stage 1b pack (brief §6, §7): the common instructions, each hypothesis's declared delta, the four examples in
three forms, and the three schemas. Packs are versioned (``version: 1``) and numbered (``pack``), hashed whole into
every run header and sample, never edited once a run used them, and not frozen: iteration revises them (plan §7).

The instrument is not in a pack (A8): the checks, the ``function`` list and the feedback sentences are frozen apart,
and a pack whose schema names other functions is refused (delta 1, D10). Arms are built here from the pack alone:
- **Instructions:** one common text with named ``$slots``; each slot has a base text (B0's), and a hypothesis's delta
  overrides only the slots it declares. Deltas declare disjoint slots, so the arms share every word but their
  hypotheses' (delta 1, D7).
- **Examples:** the same four objects, stage 1's (owner, 2026-11-30), each in r0, r1 with r0 boxes, and r1 with H3
  boxes. An arm sees its own form.
"""

from __future__ import annotations

import hashlib
import string
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import generate  # stage 1's, read-only: compact JSON, as stage 1's examples went in
import protocol  # stage 1's, read-only

from specgen1b.arms import Arm
from specgen1b.instrument import Instrument
from specgen1b.strict import FileRefused, exact_keys, read_yaml_mapping, version

_KEYS = {"version", "pack", "instructions", "user_template", "examples", "schemas"}
_FORMS = ("r0", "r1", "r1_h3")
_HYPOTHESES = ("H1", "H2", "H3")
R1_KEY_ORDER = ["format", "intent", "name", "parts", "primitives"]  # brief §3: key order is contract


def example_form(a: Arm) -> str:
    return "r1_h3" if a.h3 else a.form


@dataclass(frozen=True)
class Pack:
    number: int
    sha256: str
    common: str
    slots: dict[str, str]
    deltas: dict[str, dict[str, str]]
    user_template: str
    examples: tuple[dict[str, Any], ...]
    schemas: dict[str, dict[str, Any]]

    def instructions(self, a: Arm) -> str:
        filled = dict(self.slots)
        for h in a.hypotheses:
            filled.update(self.deltas[h])
        return string.Template(self.common).substitute(filled)

    def schema(self, a: Arm) -> dict[str, Any]:
        return self.schemas[example_form(a)]

    def messages(self, a: Arm, prompt_text: str) -> list[dict[str, str]]:
        """The system text, the four examples in the arm's form as user and assistant turns, then the prompt, as
        stage 1's A3 sends them (``generate.base_messages``)."""
        form = example_form(a)
        messages = [{"role": "system", "content": self.instructions(a)}]
        for ex in self.examples:
            messages.append({"role": "user", "content": self.user_template.format(prompt=ex["prompt"])})
            messages.append({"role": "assistant", "content": generate.compact(ex[form])})
        messages.append({"role": "user", "content": self.user_template.format(prompt=prompt_text)})
        return messages


def _slot_names(text: str) -> set[str]:
    """The common text's ``$slot`` names (``string.Template``: JSON in the text has braces, never ``$``)."""
    return set(string.Template(text).get_identifiers())


def _check_instructions(raw: Mapping[str, Any], what: str) -> None:
    exact_keys(raw, {"common", "slots", "deltas"}, what)
    if _slot_names(raw["common"]) != set(raw["slots"]):
        raise FileRefused(f"{what}: the common text's slots {sorted(_slot_names(raw['common']))} aren't its slots")
    exact_keys(raw["deltas"], set(_HYPOTHESES), f"{what}: deltas")
    claimed: dict[str, str] = {}
    for h in _HYPOTHESES:
        for slot in raw["deltas"][h]:
            if slot not in raw["slots"]:
                raise FileRefused(f"{what}: {h} overrides {slot!r}, which the common text has no slot for")
            if slot in claimed:
                raise FileRefused(f"{what}: {h} and {claimed[slot]} both override {slot!r}; deltas must be disjoint")
            claimed[slot] = h


def _schema_functions(schema: Mapping[str, Any]) -> list[str]:
    parts = schema["properties"]["parts"]["items"]["properties"]
    functions: list[str] = parts["function"]["enum"]
    return functions


def _check_schemas(raw: Mapping[str, Any], inst: Instrument, what: str) -> None:
    exact_keys(raw, set(_FORMS), what)
    if raw["r0"] != protocol.load_arms()["schema"]:
        raise FileRefused(f"{what}: r0's schema must be stage 1's, byte for byte as arms.yaml holds it")
    for form in ("r1", "r1_h3"):
        s = raw[form]
        if list(s["properties"]) != R1_KEY_ORDER or s["required"] != R1_KEY_ORDER:
            raise FileRefused(f"{what}: {form}'s keys must be {R1_KEY_ORDER}, in that order")
        if tuple(_schema_functions(s)) != inst.functions:
            raise FileRefused(f"{what}: {form}'s function enum isn't the instrument's list")


def _check_examples(raw: object, what: str) -> None:
    stage1 = [ex["prompt"] for ex in protocol.load_arms()["examples"]]
    if not isinstance(raw, list) or [ex.get("prompt") for ex in raw if isinstance(ex, dict)] != stage1:
        raise FileRefused(f"{what}: the examples must be stage 1's four objects, in order: {stage1}")
    for ex in raw:
        exact_keys(ex, {"prompt", *_FORMS}, f"{what}: {ex['prompt']}")
        for form in ("r1", "r1_h3"):
            if list(ex[form]) != R1_KEY_ORDER:
                raise FileRefused(f"{what}: {ex['prompt']} in {form} must have the keys {R1_KEY_ORDER}, in order")


def read_pack(path: Path, inst: Instrument) -> Pack:
    raw = read_yaml_mapping(path)
    exact_keys(raw, _KEYS, path.name)
    version(raw, 1, path.name)
    if type(raw["pack"]) is not int or not 1 <= raw["pack"] <= inst.sizes["max_packs"]:
        raise FileRefused(f"{path.name}: pack must be a whole number from 1 to {inst.sizes['max_packs']}")
    if path.name != f"pack_{raw['pack']:02d}.yaml":
        raise FileRefused(f"{path.name}: pack {raw['pack']} lives in pack_{raw['pack']:02d}.yaml")
    _check_instructions(raw["instructions"], f"{path.name}: instructions")
    _check_schemas(raw["schemas"], inst, f"{path.name}: schemas")
    _check_examples(raw["examples"], f"{path.name}: examples")
    ins = raw["instructions"]
    return Pack(
        number=raw["pack"],
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        common=ins["common"],
        slots=dict(ins["slots"]),
        deltas={h: dict(ins["deltas"][h]) for h in _HYPOTHESES},
        user_template=raw["user_template"],
        examples=tuple(raw["examples"]),
        schemas=dict(raw["schemas"]),
    )
