"""Standards check 6: the gate registry (boundaries §5.2, §5.4; B-4).

Every entry point untrusted input can reach has a row in ``gate_rows.py``, the table this module checks: gate name,
kind (authentication, authorization or validation), the test module holding its rejection paths, and its status (it
meets the gate contract of §5.4, it takes no input, or it is a gate-to-be with the step that hardens it). The check is
mechanical, not a reachability analysis:

- every public callable defined in a gate module (``GATE_MODULES``) has a row, so a new ``handle(raw)`` there fails;
- every public method of a class implementing one of Maxim's SEM protocols (``Sensor``, ``Modulator``) anywhere in
  ``src/`` has a row, since Maxim's objects reach the engine only through those methods; a class implements one when
  its body defines the protocol's members or a base class it names does, so a new ``Modulator`` fails, and so does a
  subclass of one that overrides ``execute``. (Members set in ``__init__`` or bases reached through an alias are not
  seen.)
- every row names a callable that exists, and its test module exists and uses that name as code (a name, an
  attribute or an import, not a comment or a string);
- every input gate (``lint_inputs.INPUT_GATES``) is a gate module.

Each gate module is held at 100% branch coverage by the repository's floor (``pyproject.toml``, ``fail_under``).
"""

from __future__ import annotations

import ast
from collections.abc import Mapping
from dataclasses import dataclass

from gate_row import Gate
from gate_rows import GATE_MODULES as _MODULES
from gate_rows import GATES as _ROWS
from gate_rows_agents import AGENT_GATE_MODULES, AGENT_GATES
from lint_inputs import INPUT_GATES


def merged(*tables: Mapping[str, Gate]) -> dict[str, Gate]:
    """The gate tables as one: a row two of them define is a programming error, not a choice between them."""
    rows: dict[str, Gate] = {}
    for table in tables:
        if both := sorted(set(rows) & set(table)):
            raise TypeError(f"gate rows defined in two tables: {both}")
        rows.update(table)
    return rows


# The agent line's rows live in their own table, so no part grows gate_rows.py (agents part 2).
GATE_MODULES = (*_MODULES, *AGENT_GATE_MODULES)
GATES = merged(_ROWS, AGENT_GATES)

KINDS = {"authentication", "authorization", "validation"}
# The members of Maxim's SEM protocols (maxim.embodiment.sem); tests/test_lint_gates.py holds them to Maxim's own.
MAXIM_PROTOCOLS = {
    "Sensor": frozenset({"name", "unit", "reading_schema", "read"}),
    "Modulator": frozenset({"name", "affordances", "execute"}),
}
EXCEPTION_BASES = {"Exception", "ValueError", "TypeError", "RuntimeError", "KeyError", "Refused"}


def _base_names(node: ast.ClassDef) -> set[str]:
    return {b.id if isinstance(b, ast.Name) else getattr(b, "attr", "") for b in node.bases}


def _is_exception(node: ast.ClassDef) -> bool:
    names = _base_names(node)
    return bool(names & EXCEPTION_BASES) or any(n.endswith("Error") for n in names)


@dataclass(frozen=True)
class _Class:
    qualified: str  # path::Name
    bases: frozenset[str]  # each base's last name
    methods: tuple[str, ...]  # public methods defined in its own body
    names: frozenset[str]  # every name its body defines


def _module_entries(rel: str, source: str) -> tuple[set[str], list[_Class]]:
    """A module's public top-level callables, and its public classes (exceptions aside)."""
    public: set[str] = set()
    classes: list[_Class] = []
    for node in ast.parse(source).body:
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef) and not node.name.startswith("_"):
            public.add(f"{rel}::{node.name}")
        elif isinstance(node, ast.ClassDef) and not node.name.startswith("_") and not _is_exception(node):
            methods, names = _members(node)
            classes.append(
                _Class(f"{rel}::{node.name}", frozenset(_base_names(node)), tuple(methods), frozenset(names))
            )
            public |= {f"{rel}::{node.name}"} | {f"{rel}::{node.name}.{m}" for m in methods}
    return public, classes


def _protocol_classes(classes: list[_Class]) -> set[str]:
    """Classes implementing a Maxim protocol: by their members, or by inheriting from one that does, so a subclass
    that overrides ``execute`` and inherits the rest is one too (step 3b review, Trust S2)."""
    found = {c.qualified for c in classes if any(m <= c.names for m in MAXIM_PROTOCOLS.values())}
    while True:
        short = {q.rsplit("::", 1)[-1] for q in found}
        more = {c.qualified for c in classes if c.bases & short} - found
        if not more:
            return found
        found |= more


def _members(node: ast.ClassDef) -> tuple[list[str], set[str]]:
    """A class's public methods, and every name its body defines (methods and class attributes)."""
    methods = [m.name for m in node.body if isinstance(m, ast.FunctionDef | ast.AsyncFunctionDef)]
    targets = [t for m in node.body if isinstance(m, ast.Assign) for t in m.targets]
    targets += [e for t in targets if isinstance(t, ast.Tuple | ast.List) for e in t.elts]  # name, kind = ...
    assigned = {t.id for t in targets if isinstance(t, ast.Name)}
    assigned |= {m.target.id for m in node.body if isinstance(m, ast.AnnAssign) and isinstance(m.target, ast.Name)}
    return [m for m in methods if not m.startswith("_")], set(methods) | assigned


def _identifiers(source: str) -> set[str]:
    """The names a test module uses as code: names, attributes, imported names. Not comments, not strings."""
    out: set[str] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Name):
            out.add(node.id)
        elif isinstance(node, ast.Attribute):
            out.add(node.attr)
        elif isinstance(node, ast.alias):
            out.add((node.asname or node.name).split(".")[-1])
    return out


def _row_problems(name: str, gate: Gate, defined: set[str], files: dict[str, str]) -> list[str]:
    out = []
    if name not in defined:
        out.append(f"gate registry: {name} names no public callable")
    if gate.kind not in KINDS:
        out.append(f"gate registry: {name} has kind {gate.kind!r}; it must be one of {sorted(KINDS)}")
    if gate.status not in ("meets", "no input") and not gate.status.startswith(("to-be: ", "partial: ")):
        out.append(
            f"gate registry: {name} has status {gate.status!r}; "
            "it meets, takes no input, or is 'partial: <what>' or 'to-be: <step>'"
        )
    short = name.rsplit("::", 1)[-1].rsplit(".", 1)[-1]
    if gate.tests not in files:
        out.append(f"gate registry: {name}'s rejection tests {gate.tests} do not exist")
    elif short not in _identifiers(files[gate.tests]):
        out.append(f"gate registry: {gate.tests} never names {short}, the gate it is the rejection tests of")
    return out


def check_gates(files: dict[str, str], gates: dict[str, Gate] | None = None) -> list[str]:
    gates = GATES if gates is None else gates
    problems = [f"gate registry: {rel} is an input gate but not a gate module" for rel in INPUT_GATES]
    problems = [p for p in problems if p.split(" ")[2] not in GATE_MODULES]
    defined: set[str] = set()
    needed: set[str] = set()
    classes: list[_Class] = []
    for rel, text in sorted(files.items()):
        # scripts/ holds file gates too (the record reader); a row may name one, but only src/'s gate modules and
        # Maxim's protocols decide which entry points need a row
        if rel.startswith(("src/", "scripts/")) and rel.endswith(".py"):
            public, found = _module_entries(rel, text)
            defined |= public
            classes += found if rel.startswith("src/") else []
            needed |= public if rel in GATE_MODULES else set()
    protocol = _protocol_classes(classes)
    needed |= {f"{c.qualified}.{m}" for c in classes if c.qualified in protocol for m in c.methods}
    problems += [
        f"gate registry: {rel} is a gate module that does not exist" for rel in GATE_MODULES if rel not in files
    ]
    problems += [f"gate registry: {name} is an entry point with no row" for name in sorted(needed - set(gates))]
    for name, gate in sorted(gates.items()):
        problems += _row_problems(name, gate, defined, files)
    return problems
