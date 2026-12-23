"""Standards check: no consumer names a need (`docs/design/bodies.md` §8.2; `sem_stimuli.md` §7.4's "no central
switch").

Every consumer of the needs (the law step, the needs table, the header, the digest, the save, the stimulus models)
iterates the registry, so adding a need edits no consumer. A consumer that names one, as a string literal equal to a
shipped need's or coupling's name, one of its store, effector or plant-input names, or one of its fields
(``<need>.<member>``, an effector's ``.sum`` included), is a finding. The names come from the shipped files,
``data/needs/<need>.yaml`` and ``data/needs/couplings/<coupling>.yaml``; a need's own module,
``src/simcore/core/body/needs/<need>.py``, and the tests may name it. A file the lint can't parse is a finding of its
own, never skipped.
"""

from __future__ import annotations

import ast
from collections.abc import Iterator, Mapping

import yaml

NEEDS = "data/needs/"
COUPLINGS = "data/needs/couplings/"
MODULES = "src/simcore/core/body/needs/"
SUM = "sum"  # an effector's running sum, `simcore.core.body.needs.registry.SUM`
PERIOD = "period.ticks"  # the ticks lived of the period, `simcore.core.body.needs.registry.PERIOD`
SCANNED = ("src/", "scripts/")


def need_names(files: Mapping[str, str]) -> dict[str, str]:
    """Each name a shipped need or coupling brings, mapped to the need or coupling it belongs to."""
    names: dict[str, str] = {}
    for rel, text in sorted(files.items()):
        if not rel.endswith(".yaml") or not rel.startswith(NEEDS):
            continue
        stem = rel.rsplit("/", 1)[1].removesuffix(".yaml")
        names[stem] = stem
        if rel.startswith(COUPLINGS):
            continue
        doc = yaml.safe_load(text) or {}
        for member in _members(doc):
            names[member] = names[f"{stem}.{member}"] = stem
        for effector in doc.get("effectors") or {}:
            names[f"{stem}.{effector}.{SUM}"] = stem
        names[f"{stem}.{PERIOD}"] = stem
    return names


def _members(doc: Mapping[str, object]) -> Iterator[str]:
    yield from doc.get("stores") or {}  # type: ignore[misc]  # a need file's mapping of stores
    yield from doc.get("effectors") or {}  # type: ignore[misc]
    for entry in doc.get("plant_inputs") or []:  # type: ignore[attr-defined]
        # a bare string is the file's error, which its loader refuses; the lint still reads the name it gives
        yield str(entry["name"]) if isinstance(entry, dict) else str(entry)


def check_need_names(files: Mapping[str, str]) -> list[str]:
    """Every string literal in ``src/`` and ``scripts/`` that names a shipped need, outside that need's own module."""
    names = need_names(files)
    if not names:
        return []
    found = []
    for rel, text in sorted(files.items()):
        if not rel.endswith(".py") or not rel.startswith(SCANNED) or rel == "scripts/lint_need_names.py":
            continue
        try:
            tree = ast.parse(text)
        except SyntaxError as error:
            found.append(f"{rel}: the need-name lint can't parse it: {error.msg} (line {error.lineno})")
            continue
        found += _named(rel, tree, names)
    return found


def _named(rel: str, tree: ast.AST, names: Mapping[str, str]) -> list[str]:
    found = []
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Constant) and isinstance(node.value, str)):
            continue
        owner = names.get(node.value)
        if owner is not None and rel != f"{MODULES}{owner}.py":
            found.append(
                f"{rel}:{node.lineno}: names need {owner!r} ({node.value!r}); a consumer iterates the registry "
                "and names no need (bodies.md §8.2)"
            )
    return found
