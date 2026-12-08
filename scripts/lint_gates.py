"""Standards check 6: the gate registry (boundaries §5.2, §5.4; B-4).

Every entry point untrusted input can reach has a row: gate name, kind (authentication, authorization or validation),
the test module holding its rejection paths, and its status (it meets the gate contract of §5.4, it takes no input,
or it is a gate-to-be with the step that hardens it). The check is mechanical, not a reachability analysis:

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
from dataclasses import dataclass

from lint_inputs import INPUT_GATES

KINDS = {"authentication", "authorization", "validation"}
# The members of Maxim's SEM protocols (maxim.embodiment.sem); tests/test_lint_gates.py holds them to Maxim's own.
MAXIM_PROTOCOLS = {
    "Sensor": frozenset({"name", "unit", "reading_schema", "read"}),
    "Modulator": frozenset({"name", "affordances", "execute"}),
}
EXCEPTION_BASES = {"Exception", "ValueError", "TypeError", "RuntimeError", "KeyError", "Refused"}


@dataclass(frozen=True)
class Gate:
    kind: str
    tests: str  # the module that holds its rejection paths
    status: str  # "meets", "no input", "partial: <what is missing>", or "to-be: <the step that hardens it>"


_V = "validation"
_ACT = "tests/test_act_validation.py"
_VAL = "tests/test_validation.py"
_SEM = "tests/test_sem_bridge.py"
_CON = "tests/test_constructors.py"
_EXT = "tests/test_extremes.py"
_FMT = "tests/test_formats.py"
_SIM = "tests/test_simulation.py"
_WIRE = "tests/test_wire.py"
_HOST = "tests/test_host.py"
_REC = "tests/test_records.py"
_IMG = "tests/test_imagination.py"
_FUEL = "tests/test_fuel_catalogue.py"
_LOG = "tests/test_intent_log.py"
_INPUTS = "tests/test_inputs.py"
_REPLAY = "tests/test_replay.py"
# §5.4 asks anything agent-facing (errors, receipts) to answer in a closed code vocabulary. Since step 3b part (b) every
# refusal these gates give carries a code (simcore.core.refusals, WT-S1), and the membrane answers an agent with the
# code alone (step 3b review, Trust S3).

GATE_MODULES = (
    "src/simcore/adapters/loaders.py",
    "src/simcore/core/schema.py",
    "src/simcore/adapters/sem/bridge.py",
    "src/simcore/core/imagination.py",
    "src/simcore/core/intents.py",
    "src/simcore/core/chemistry.py",
    "src/simcore/core/fuel_catalogue.py",
    "src/simcore/protocol/tiers.py",
    "src/simcore/core/converters.py",
    "src/simcore/core/text.py",
    "src/simcore/protocol/strict_json.py",
    "src/simcore/protocol/messages.py",
    "src/simcore/protocol/frame_header.py",
    "src/simcore/protocol/catalogue.py",
    "src/simcore/protocol/grammar.py",
    "src/simcore/host/server.py",
    "src/simcore/host/tokens.py",
    "src/simcore/host/sessions.py",
    "src/simcore/host/intent_log.py",
    "src/simcore/host/recorder.py",
    "src/simcore/core/inputs.py",
)

_SCHEMA_READERS = (
    "Real", "Real.convert", "Whole", "Whole.convert", "Vector", "Vector.convert", "Rgb", "Rgb.convert", "Text",
    "Text.convert", "Identity", "Identity.convert", "Nested", "Nested.convert", "Tagged", "Tagged.convert", "ListOf",
    "ListOf.convert", "MapOf", "MapOf.convert", "Field", "Field.read", "Schema", "Schema.read", "Schema.check",
    "read_version", "Format", "Format.read",
)  # fmt: skip
# what each converter refuses (the generated tests' input) and a schema's fields by name: descriptions, not readers
_SCHEMA_DESCRIPTIONS = (
    "Real.bad", "Whole.bad", "Vector.bad", "Rgb.bad", "Text.bad", "Identity.bad", "Nested.bad", "Tagged.bad",
    "ListOf.bad", "MapOf.bad", "Schema.by_name", "schemas_within",
)  # fmt: skip

GATES: dict[str, Gate] = {
    # file gates: strict YAML, a version, closed keys, ValueError only, bounded echo; not agent-facing
    "src/simcore/adapters/loaders.py::read_yaml": Gate(_V, _ACT, "meets"),
    # records_layout §4: the strict grammar on text that is not a whole file (a record's front matter), and the one
    # reader of the record format, a file gate over the repository's shared records
    "src/simcore/adapters/loaders.py::read_yaml_text": Gate(_V, _REC, "meets"),
    "scripts/records.py::read_record": Gate(_V, _REC, "meets"),
    "src/simcore/adapters/loaders.py::existing_directory": Gate(_V, _VAL, "meets"),
    # B29: the data locator's handle, which joins bare names only and which only these gates open
    "src/simcore/adapters/loaders.py::DataPath": Gate(_V, _VAL, "meets"),
    # an operator's rig name: a malformed name is a ValueError; a well-formed name with no file is the gate's
    # FileNotFoundError (an OSError), which tells an operator the rig is missing rather than malformed
    "src/maxim_overdrive/data.py::rig_profile": Gate(
        _V, _VAL, "partial: a missing rig file raises FileNotFoundError, not ValueError (delta round 5, D5-N1)"
    ),
    "src/simcore/adapters/loaders.py::load_materials": Gate(_V, _VAL, "meets"),
    "src/simcore/adapters/loaders.py::load_action_limits": Gate(_V, _ACT, "meets"),
    # fire's data (6.0a, fire_solid §5.1): the chemistry, the recipes (a directory, in sorted name order) and the limits
    "src/simcore/adapters/loaders.py::load_chemistry": Gate(_V, _FUEL, "meets"),
    "src/simcore/adapters/loaders.py::load_recipes": Gate(_V, _FUEL, "meets"),
    "src/simcore/adapters/loaders.py::load_world_limits": Gate(_V, _FUEL, "meets"),
    # the documents a world is built from and its log's header digests, and a log's text (6c, boundaries §6.3)
    "src/simcore/adapters/loaders.py::read_recipe_documents": Gate(_V, _INPUTS, "meets"),
    "src/simcore/adapters/loaders.py::read_log_text": Gate(_V, _LOG, "meets"),
    "src/simcore/protocol/tiers.py::RigProfile": Gate(_V, _VAL, "meets"),
    "src/simcore/protocol/tiers.py::RigProfile.load": Gate(_V, _VAL, "meets"),
    # builders from a document their Format has already read: the Format is the gate (step 3b(b) review, A1)
    "src/simcore/protocol/tiers.py::RigProfile.from_document": Gate(_V, _FMT, "no input"),
    # the one reader every format applies (simcore.core.schema): its converters, fields, schemas and versions
    **{f"src/simcore/core/schema.py::{name}": Gate(_V, _FMT, "meets") for name in _SCHEMA_READERS},
    **{f"src/simcore/core/schema.py::{name}": Gate(_V, _FMT, "no input") for name in _SCHEMA_DESCRIPTIONS},
    # converters beyond schema's numbers and names (the wire's first), and the two text rules
    **{
        f"src/simcore/core/converters.py::{n}": Gate(_V, "tests/test_converters.py", "meets")
        for n in (
            "Wholes",
            "Wholes.convert",
            "Choice",
            "Choice.convert",
            "Flag",
            "Flag.convert",
            "Digest",
            "Digest.convert",
            "Opaque",
            "Opaque.convert",
            "WireName",
            "WireName.convert",
        )
    },
    **{
        f"src/simcore/core/converters.py::{n}.bad": Gate(_V, "tests/test_converters.py", "no input")
        for n in (
            "Wholes",
            "Choice",
            "Flag",
            "Digest",
            "Opaque",
            "WireName",
        )
    },
    **{
        f"src/simcore/core/schema.py::{n}": Gate(_V, "tests/test_converters.py", "no input")
        for n in (
            "Converter",
            "Converter.convert",
            "Converter.bad",
            "item_count",
        )
    },
    "src/simcore/core/text.py::player_text": Gate(_V, "tests/test_text.py", "meets"),
    "src/simcore/core/text.py::visible_name": Gate(_V, "tests/test_text.py", "meets"),
    # the wire (boundaries §5.3, §9.1): the strict JSON decoder, decode and stage 1 of client messages, and the frame
    # grammar's reader, which the client mirrors (client/addons/engine/net/) and the save will use
    # the host (boundaries §5.3): the handshake admits a connection, a token binds its role, and HostOnly decides time
    "src/simcore/host/server.py::start": Gate("authentication", _HOST, "meets"),
    "src/simcore/host/server.py::HostConfig": Gate("authentication", _HOST, "no input"),
    "src/simcore/host/tokens.py::Tokens.match": Gate("authentication", _HOST, "meets"),
    **{
        f"src/simcore/host/tokens.py::{n}": Gate("authentication", _HOST, "no input")
        for n in ("Role", "Tokens", "Tokens.fresh", "Tokens.host", "Tokens.guests", "Tokens.role", "write_token_file")
    },
    "src/simcore/host/sessions.py::Sessions.open": Gate("authentication", _HOST, "meets"),
    "src/simcore/host/sessions.py::HostOnly.decide": Gate("authorization", _HOST, "meets"),
    "src/simcore/host/sessions.py::TimeAuthority.decide": Gate("authorization", _HOST, "meets"),
    **{
        f"src/simcore/host/sessions.py::{n}": Gate("authorization", _HOST, "no input")
        for n in (
            "Session",
            "SessionView",
            "SessionView.role_of",
            "Decision",
            "TimeAuthority",
            "HostOnly",
            "Sessions",
            "Sessions.close",
            "Sessions.view",
        )
    },
    "src/simcore/protocol/strict_json.py::decode": Gate(_V, _WIRE, "meets"),
    "src/simcore/protocol/strict_json.py::encode": Gate(_V, _WIRE, "no input"),
    "src/simcore/protocol/strict_json.py::integers_only": Gate(_V, _WIRE, "meets"),
    "src/simcore/protocol/messages.py::read_message": Gate(_V, _WIRE, "meets"),
    **{
        f"src/simcore/protocol/messages.py::{n}": Gate(_V, _WIRE, "no input")
        for n in (
            "Hello",
            "Move",
            "MoveTo",
            "Kindle",
            "Time",
            "Snapshot",
        )
    },
    "src/simcore/protocol/frame_header.py::read_header": Gate(_V, _WIRE, "meets"),
    **{
        f"src/simcore/protocol/frame_header.py::{n}": Gate(_V, _WIRE, "no input")
        for n in (
            "Grid",
            "Table",
            "Array",
            "Header",
        )
    },
    "src/simcore/protocol/catalogue.py::Channel": Gate(_V, _WIRE, "meets"),
    **{
        f"src/simcore/protocol/catalogue.py::{n}": Gate(_V, _WIRE, "no input")
        for n in (
            "Channel.description",
            "describe",
            "catalogue_hash",
            "render",
        )
    },
    "src/simcore/protocol/grammar.py::decode_frame": Gate(_V, _WIRE, "meets"),
    **{
        f"src/simcore/protocol/grammar.py::{n}": Gate(_V, _WIRE, "no input")
        for n in (
            "DecodedFrame",
            "encode_cells",
            "pack",
        )
    },
    "src/simcore/core/materials.py::MaterialTable.from_document": Gate(_V, _FMT, "no input"),
    "src/simcore/core/limits.py::ActionLimits.from_document": Gate(_V, _FMT, "no input"),
    # validating constructors the loaders and the actions build (§5.1)
    "src/simcore/core/materials.py::Material": Gate(_V, _CON, "meets"),
    "src/simcore/core/materials.py::MaterialTable": Gate(_V, _CON, "meets"),
    "src/simcore/core/limits.py::ActionLimits": Gate(_V, _ACT, "meets"),
    "src/simcore/core/limits.py::WorldLimits": Gate(_V, _FUEL, "meets"),
    "src/simcore/core/limits.py::WorldLimits.from_document": Gate(_V, _FMT, "no input"),
    # fire's chemistry and recipes: converters, validating constructors and the catalogue over all the tables (6.0a)
    **{
        f"src/simcore/core/chemistry.py::{n}": Gate(_V, _FUEL, "meets")
        for n in (
            "Element",
            "Element.convert",
            "Amounts",
            "Amounts.convert",
            "Citation",
            "Citation.convert",
            "names_once",
            "sums_to_one",
            "checked",
            "Component",
            "Species",
            "Reaction",
            "Chemistry",
            "duplicate_ids",
        )
    },
    **{
        f"src/simcore/core/chemistry.py::{n}": Gate(_V, _FUEL, "no input")
        for n in (
            "Element.bad",
            "Amounts.bad",
            "Citation.bad",
            "Component.has_composition",
            "Chemistry.from_document",
            "dangling",
        )
    },
    **{
        f"src/simcore/core/fuel_catalogue.py::{n}": Gate(_V, _FUEL, "meets")
        for n in ("Interval", "Interval.convert", "Variant", "Recipe", "FuelCatalogue")
    },
    **{
        f"src/simcore/core/fuel_catalogue.py::{n}": Gate(_V, _FUEL, "no input")
        for n in (
            "Interval.bad",
            "Recipe.from_document",
            "Recipe.admitted",
            "Recipe.variant_specs",
            "Recipe.strip_length_m",
            "Recipe.max_nodes_per_part",
            "FuelCatalogue.by_name",
            "bulk_tolerance",
        )
    },
    "src/simcore/core/world.py::HeatSource": Gate(_V, _ACT, "meets"),
    # stage 1 of every action: typed parsing, finiteness and ceilings
    "src/simcore/core/intents.py::parse_action": Gate(_V, _ACT, "meets"),
    "src/simcore/core/intents.py::Strike": Gate(_V, _ACT, "meets"),
    "src/simcore/core/intents.py::Strike.check": Gate(_V, _ACT, "meets"),
    "src/simcore/core/intents.py::Ignite": Gate(_V, _ACT, "meets"),
    "src/simcore/core/intents.py::Ignite.check": Gate(_V, _ACT, "meets"),
    "src/simcore/core/intents.py::Extinguish": Gate(_V, _ACT, "no input"),
    "src/simcore/core/intents.py::Extinguish.check": Gate(_V, _ACT, "no input"),
    "src/simcore/core/intents.py::LogRecord": Gate(_V, _SIM, "meets"),
    "src/simcore/core/intents.py::LogRecord.key": Gate(_V, _SIM, "no input"),
    "src/simcore/core/intents.py::LogRecord.kind_rank": Gate(_V, _SIM, "no input"),
    "src/simcore/core/intents.py::LogRecord.intent": Gate(_V, _LOG, "no input"),
    "src/simcore/core/intents.py::read_record": Gate(_V, _LOG, "meets"),
    "src/simcore/core/intents.py::record_document": Gate(_V, _LOG, "no input"),
    # the intent log (6c, sim_core §14): a format other people hold (bug reports), read whole, line by line
    "src/simcore/host/intent_log.py::read_log": Gate(_V, _LOG, "meets"),
    "src/simcore/host/intent_log.py::Header": Gate(_V, _LOG, "meets"),
    "src/simcore/host/intent_log.py::Header.read": Gate(_V, _LOG, "meets"),
    "src/simcore/host/intent_log.py::TickRule": Gate(_V, _LOG, "no input"),
    "src/simcore/host/intent_log.py::TickRule.check": Gate(_V, _LOG, "meets"),  # the reader's and the writer's one rule
    # the writer: a batch its reader would refuse, a line past its budget or a tick past the log's, refused unlogged
    "src/simcore/host/recorder.py::Recorder": Gate(_V, _LOG, "meets"),
    "src/simcore/host/recorder.py::Recorder.step": Gate(_V, _LOG, "meets"),
    "src/simcore/host/recorder.py::Recorder.header": Gate(_V, _LOG, "no input"),
    "src/simcore/host/recorder.py::header_of": Gate(_V, _LOG, "no input"),
    # a world's documents (6c review BLOCKER): each read by its format, the fuel tables judged, before a world is built
    "src/simcore/core/inputs.py::build": Gate(_V, _INPUTS, "meets"),
    "src/simcore/core/inputs.py::WorldDocuments": Gate(_V, _INPUTS, "no input"),
    "src/simcore/core/inputs.py::WorldInputs": Gate(_V, _INPUTS, "no input"),
    **{
        f"src/simcore/host/intent_log.py::{n}": Gate(_V, _LOG, "no input")
        for n in (
            "Header.document",
            "Header.world",
            "Header.environment",
            "Header.sem",
            "Header.first_tick",
            "Header.config",
            "encode_line",
            "tick_line",
            "TickBatch",
            "Log",
            "TickRule.close",
            "TickRule.tick",
            "world_of",
            "raised_name",
            "Ending",
            "step_tick",
        )
    },
    # stage 2: the world checks, which the host's step will call directly from phase1/agents
    "src/simcore/core/applier.py::Applier.apply": Gate("authorization", _CON, "meets"),
    # imagined objects: stage 1 (spec constructors, budgets before allocation), then stage 2, the world's one judgement
    "src/simcore/core/imagination.py::Budget": Gate(_V, _CON, "meets"),
    "src/simcore/core/imagination.py::parse": Gate(_V, _IMG, "meets"),
    "src/simcore/core/imagination.py::Imagine": Gate(_V, _IMG, "meets"),
    "src/simcore/core/imagination.py::Imagine.placed": Gate(_V, _IMG, "no input"),
    "src/simcore/core/imagination.py::Imagine.check": Gate(_V, _IMG, "no input"),
    "src/simcore/core/imagination.py::judge": Gate("authorization", _IMG, "meets"),
    "src/simcore/core/imagination.py::Judged": Gate(_V, _IMG, "no input"),
    "src/simcore/core/imagination.py::requests": Gate(_V, _IMG, "no input"),
    "src/simcore/core/imagination.py::validate": Gate(_V, _IMG, "meets"),
    "src/simcore/core/scene.py::primitives_from_data": Gate(_V, _VAL, "meets"),
    "src/simcore/core/scene.py::Box": Gate(_V, _EXT, "meets"),
    "src/simcore/core/scene.py::Cylinder": Gate(_V, _EXT, "meets"),
    "src/simcore/core/scene.py::Scene.from_dict": Gate(
        _V, _FMT, "partial: no cell budget before Scene.build allocates the grid, until step 5a's memory budget (T1-S6)"
    ),
    "src/simcore/core/scene.py::Scene": Gate(_V, _VAL, "meets"),
    "src/simcore/core/scene.py::Spawn": Gate(_V, "tests/test_scene_v1.py", "meets"),
    "src/simcore/core/scene.py::Spawn.from_document": Gate(_V, "tests/test_scene_v1.py", "no input"),
    "src/simcore/core/checks.py::identity_key": Gate(_V, "tests/test_scene_v1.py", "meets"),
    # the SEM membrane: Maxim's calls arrive through these methods
    "src/simcore/adapters/sem/bridge.py::StructureModulator": Gate(_V, _VAL, "meets"),
    "src/simcore/adapters/sem/bridge.py::StructureModulator.affordances": Gate(_V, _ACT, "no input"),
    "src/simcore/adapters/sem/bridge.py::StructureModulator.execute": Gate("authorization", _ACT, "meets"),
    "src/simcore/adapters/sem/bridge.py::RegionInstrument": Gate(_V, "tests/test_frames.py", "meets"),
    "src/simcore/adapters/sem/bridge.py::RegionInstrument.name": Gate(_V, _VAL, "no input"),
    "src/simcore/adapters/sem/bridge.py::RegionInstrument.unit": Gate(_V, _VAL, "no input"),
    "src/simcore/adapters/sem/bridge.py::RegionInstrument.reading_schema": Gate(_V, _VAL, "no input"),
    "src/simcore/adapters/sem/bridge.py::RegionInstrument.value": Gate(_V, _VAL, "no input"),
    "src/simcore/adapters/sem/bridge.py::RegionInstrument.read": Gate(_V, _SEM, "no input"),
    # the membrane's write half (sim_core.md §13): an interface its test or host implements; it carries a typed action
    # stage 1 already parsed, and Simulation.step's batch check and the applier judge it
    "src/simcore/adapters/sem/bridge.py::Port": Gate(_V, _SEM, "no input"),
    "src/simcore/adapters/sem/bridge.py::Port.limits": Gate(_V, _SEM, "no input"),
    "src/simcore/adapters/sem/bridge.py::Port.submit": Gate(_V, _SEM, "no input"),
    "src/simcore/adapters/sem/bridge.py::region_parts": Gate(_V, _ACT, "meets"),
    "src/simcore/adapters/sem/bridge.py::to_maxim_entity": Gate(_V, _ACT, "meets"),
}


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
