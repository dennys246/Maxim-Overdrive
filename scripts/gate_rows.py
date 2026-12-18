"""The gate registry's rows (boundaries §5.2, §5.4; B-4): every entry point untrusted input can reach, its kind, the
test module holding its rejection paths and its status. ``lint_gates.py`` is the check that holds the tree to them;
this module is only the table, so a new gate adds a row here and the check doesn't change.
"""

from __future__ import annotations

from dataclasses import dataclass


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
_CHEM = "tests/test_chemistry.py"
_LOG = "tests/test_intent_log.py"
_INPUTS = "tests/test_inputs.py"
_REPLAY = "tests/test_replay.py"
_LANES = "tests/test_sem_lanes.py"
_ITEMS = "tests/test_item_types.py"
_BODY = "tests/test_body_spec.py"
_NEEDS = "tests/test_needs.py"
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
    "src/simcore/core/fuel_fields.py",
    "src/simcore/core/fuel_closure.py",
    "src/simcore/core/fuel_composition.py",
    "src/simcore/core/fuel_thermal.py",
    "src/simcore/core/fuel_feeds.py",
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
    "src/simcore/host/log_step.py",
    "src/simcore/host/intent_log_v0.py",
    "src/simcore/host/lane_chains.py",
    "src/simcore/host/recorder.py",
    "src/simcore/core/inputs.py",
    "src/simcore/core/item_types.py",
    "src/simcore/core/body/archetype.py",
    "src/simcore/core/body/need_files.py",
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
    # 5b (bodies.md §5.1, O176): item types and the append-only index that numbers them
    "src/simcore/adapters/loaders.py::load_item_types": Gate(_V, _ITEMS, "meets"),
    # the cross-field rules a format can't state, over a document ITEM_TYPE or ITEM_TYPE_INDEX read
    **{f"src/simcore/core/item_types.py::{n}": Gate(_V, _ITEMS, "meets") for n in ("ItemTypes.build", "type_numbers")},
    # builders from a document their Format has already read: the Format is the gate (Trust S1, as RigProfile's)
    **{
        f"src/simcore/core/item_types.py::{n}": Gate(_V, _ITEMS, "no input")
        for n in ("ItemType", "ItemType.from_document", "ItemTypes", "Consumable")
    },
    # 5b (bodies.md §3, §4, §8.2): the archetype, the body instance, and need and coupling files
    "src/simcore/adapters/loaders.py::load_archetype": Gate(_V, _BODY, "meets"),
    "src/simcore/adapters/loaders.py::load_need_file": Gate(_V, _NEEDS, "meets"),
    "src/simcore/adapters/loaders.py::load_coupling_file": Gate(_V, _NEEDS, "meets"),
    # a join carries the instance inline from a log others hold: it reads its own document (Trust S1)
    "src/simcore/core/body/archetype.py::BodyInstance.read": Gate(_V, _BODY, "meets"),
    # builders from a document their Format has already read: the Format is the gate, and the cross-field rules a
    # format can't state are each tested by its refusal (Trust S1)
    **{
        f"src/simcore/core/body/archetype.py::{n}": Gate(_V, _BODY, "no input")
        for n in ("Archetype", "Archetype.from_document", "BodyInstance", "Pose", "Posture", "SkinPoint")
    },
    **{
        f"src/simcore/core/body/need_files.py::{n}": Gate(_V, _NEEDS, "no input")
        for n in (
            "NeedFile",
            "NeedFile.from_document",
            "CouplingFile",
            "CouplingFile.from_document",
            "Range",
            "Store",
            "Effector",
            "Band",
        )
    },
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
            "Unit",
            "Unit.convert",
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
            "Unit",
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
        f"src/simcore/core/fuel_fields.py::{n}": Gate(_V, _FUEL, "meets")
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
            "duplicate_ids",
        )
    },
    **{
        f"src/simcore/core/fuel_fields.py::{n}": Gate(_V, _FUEL, "no input")
        for n in ("Element.bad", "Amounts.bad", "Citation.bad", "dangling")
    },
    **{
        f"src/simcore/core/chemistry.py::{n}": Gate(_V, _FUEL, "meets")
        for n in ("Component", "Species", "Reaction", "Cutoff", "Chemistry")
    },
    # chemistry v1: RAMPs and transitions (fire_solid §4.1, fire_model §2.3)
    **{
        f"src/simcore/core/fuel_thermal.py::{n}": Gate(_V, _CHEM, "meets")
        for n in ("RampPoints", "RampPoints.convert", "Ramp")
    },
    "src/simcore/core/chemistry.py::Transition": Gate(_V, _CHEM, "meets"),
    **{
        f"src/simcore/core/fuel_thermal.py::{n}": Gate(_V, _CHEM, "no input")
        for n in ("RampPoints.bad", "Ramp.value", "Ramp.integral", "thermal_property")
    },
    **{
        f"src/simcore/core/chemistry.py::{n}": Gate(_V, _CHEM, "no input")
        for n in ("Component.properties", "Species.properties", "Chemistry.property_at", "Chemistry.sensible_j_kg")
    },
    **{
        f"src/simcore/core/chemistry.py::{n}": Gate(_V, _FUEL, "no input")
        for n in (
            "Reaction.rate_per_s",
            "Cutoff.lowest_cut_k",
            "Chemistry.from_document",
        )
    },
    # chemistry v1: fire_model §9.1's closure over every move, and the compositions it reads
    **{f"src/simcore/core/fuel_closure.py::{n}": Gate(_V, _CHEM, "meets") for n in ("atoms_close", "heats_close")},
    "src/simcore/core/fuel_composition.py::fractions_sum": Gate(_V, _CHEM, "meets"),
    **{f"src/simcore/core/fuel_closure.py::{n}": Gate(_V, _CHEM, "no input") for n in ("Move", "Move.coefficients")},
    "src/simcore/core/fuel_composition.py::elemental": Gate(_V, _CHEM, "no input"),
    **{
        f"src/simcore/core/fuel_feeds.py::{n}": Gate(_V, _FUEL, "no input")
        for n in ("Feeds", "Feeds.of", "Feeds.largest", "Feeds.liquids_reached")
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
            "Recipe.stretch",
            "Recipe.deepest_m",
            "FuelCatalogue.by_name",
            "FuelCatalogue.feeds",
            "bulk_tolerance",
            "first_node_m",
            "node_reach_m",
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
    # v1 (the SEM 5a half, O191): a v0 header migrates, refused if it fills a SEM slot; lane members where the rule
    # puts them, in their one form
    "src/simcore/host/intent_log_v0.py::from_v0": Gate(_V, _LOG, "meets"),
    "src/simcore/host/intent_log_v0.py::to_v0": Gate(_V, _LOG, "no input"),
    "src/simcore/host/lane_chains.py::Chains.placed": Gate(_V, _LANES, "meets"),
    **{
        f"src/simcore/host/lane_chains.py::{n}": Gate(_V, _LANES, "no input")
        for n in ("Chains", "Chains.advance", "LaneLine")
    },
    # the writer: a batch its reader would refuse, a line past its budget or a tick past the log's, refused unlogged
    "src/simcore/host/recorder.py::Recorder": Gate(_V, _LOG, "meets"),
    "src/simcore/host/recorder.py::Recorder.step": Gate(_V, _LOG, "meets"),
    "src/simcore/host/recorder.py::Recorder.header": Gate(_V, _LOG, "no input"),
    "src/simcore/host/recorder.py::header_of": Gate(_V, _LOG, "meets"),
    "src/simcore/host/recorder.py::tick_line_bytes": Gate(_V, _LANES, "no input"),
    # a world's documents (6c review BLOCKER): each read by its format, the fuel tables judged, before a world is built
    "src/simcore/core/inputs.py::build": Gate(_V, _INPUTS, "meets"),
    "src/simcore/core/inputs.py::WorldDocuments": Gate(_V, _INPUTS, "no input"),
    "src/simcore/core/inputs.py::WorldInputs": Gate(_V, _INPUTS, "no input"),
    # their identity (6c delta, O153): values built from documents already read, compared and shown, never parsed
    **{
        f"src/simcore/core/inputs.py::{n}": Gate(_V, _INPUTS, "no input")
        for n in ("Entry", "Entry.document", "Identity", "Identity.differences", "Identity.document")
    },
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
            "sem_of",
            "Header.lanes",
        )
    },
    **{
        f"src/simcore/host/log_step.py::{n}": Gate(_V, _LOG, "no input") for n in ("raised_name", "Ending", "step_tick")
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
