"""The gate registry's rows for the agent line (agent_channel.md; agents part 2 onward), so no part grows
``gate_rows.py``: ``lint_gates.py`` merges them with its table and refuses a row both define. Part 2's are
``data/agents/``'s gate and formats, and the worker's own gate, its argv and its surroundings (agent_channel.md §1);
the channel's codec is part 3's; part 4's are the log's SEM side: the pid, the lane names, a restored segment's
standing lanes and log v2's migration.
"""

from __future__ import annotations

from gate_row import Gate

_V = "validation"
_DATA = "tests/test_agents_worker_data.py"
_SEAL = "tests/test_agents_worker_seal.py"
_UNITS = "tests/test_agents_worker_units.py"
_FMT = "tests/test_formats.py"
_STIM = "tests/test_stimuli_wire.py"
_ROWS = "tests/test_stimuli_rows.py"
_AGLOG = "tests/test_agents_log.py"
_LOG = "tests/test_intent_log.py"
_REPEATED = "partial: a repeated key is refused by the codec that parses its document (agent line part 3), not here"

AGENT_GATE_MODULES = (
    "src/simcore/adapters/agent_files.py",
    "src/simcore/core/agent_data.py",
    "src/simcore/host/agent_worker.py",
    "src/simcore/host/agent_channel.py",
    "src/simcore/core/stimuli/wire.py",
    "src/simcore/core/stimuli/schema.py",
    "src/simcore/core/stimuli/receipts.py",
    "src/simcore/core/stimuli/timing.py",
    "src/simcore/core/stimuli/lane_names.py",
    "src/simcore/host/intent_log_v2.py",
)

AGENT_GATES: dict[str, Gate] = {
    # data/agents/ (ST-S5, TB-S6): each file through its format, then the rules across them
    **{
        f"src/simcore/adapters/agent_files.py::{n}": Gate(_V, _DATA, "meets")
        for n in ("load_worker_limits", "load_thought_budget", "load_agent_streams", "load_agent_data")
    },
    # builders from a document their Format has already read, and the cross-field rules a format can't state, each
    # refused by its test (a hand-built value is held to its file's rules)
    **{
        f"src/simcore/core/agent_data.py::{n}": Gate(_V, _DATA, "meets")
        for n in ("WorkerLimits", "ThoughtBudget", "StreamKeys", "StreamKeys.key", "AgentData")
    },
    **{
        f"src/simcore/core/agent_data.py::{n}": Gate(_V, _FMT, "no input")
        for n in (
            "WorkerLimits.from_document",
            "ThoughtBudget.from_document",
            "StreamKeys.from_document",
        )
    },
    "src/simcore/core/agent_data.py::AgentData.unverified": Gate(_V, _DATA, "no input"),
    # the worker's own gate (agent_channel.md §1): its argv, its descriptor and its surroundings, each refused with
    # its typed exit status before anything of Maxim's runs
    **{
        f"src/simcore/host/agent_worker.py::{n}": Gate(_V, _UNITS, "meets")
        for n in (
            "parse_args",
            "adopt_channel",
            "check_environment",
            "check_home",
            "check_stdio",
            "open_descriptors",
            "seal",
            "main",
        )
    },
    "src/simcore/host/agent_worker.py::serve": Gate(_V, _UNITS, "to-be: agents part 3, whose codec reads each frame"),
    **{
        f"src/simcore/host/agent_worker.py::{n}": Gate(_V, _UNITS, "no input")
        for n in ("Args", "Surroundings", "surroundings", "set_limits", "engage_latch", "OneAgent", "OneAgent.build")
    },
    # the host's half: what it builds is its own; a worker's exit status is read into a closed vocabulary or None
    "src/simcore/host/agent_channel.py::exit_refusal": Gate(_V, _UNITS, "meets"),
    "src/simcore/host/agent_channel.py::WorkerRefusal": Gate(_V, _UNITS, "no input"),
    "src/simcore/host/agent_channel.py::StderrRing.purge": Gate(_V, _UNITS, "no input"),
    **{
        f"src/simcore/host/agent_channel.py::{n}": Gate(_V, _SEAL, "no input")
        for n in (
            "hash_seed",
            "worker_environment",
            "worker_argv",
            "prepare_home",
            "spawn_worker",
            "StderrRing",
            "StderrRing.tail",
            "StderrRing.join",
            "Worker",
            "Worker.close",
        )
    },
    # the stimulus contract's core half (agents part 1, sem_stimuli.md §3.2, §4.2, §6.2): what crosses the agent
    # channel is refused at its type and its reader, every rejection path tested; writers take typed values only.
    # Its readers take a document the channel's strict JSON codec parsed, which alone refuses a repeated key.
    **{
        f"src/simcore/core/stimuli/wire.py::{n}": Gate(_V, _STIM, "meets")
        for n in ("Receipt", "Binding", "BindingTable", "BoundFrame", "read_hex_float")
    },
    "src/simcore/core/stimuli/wire.py::read_bound_frame": Gate(_V, _STIM, _REPEATED),
    **{
        f"src/simcore/core/stimuli/wire.py::{n}": Gate(_V, _STIM, "no input")
        for n in ("ReceiptKind", "binding_table_document", "bindings_digest", "bound_frame_document", "hex_float")
    },
    # the rows and the binding table's format (O268): a table is read by its Format, then held to the body's sites;
    # a row and its lookup take only the code's own names (review round 1, TB-4)
    "src/simcore/core/stimuli/schema.py::validate_bindings": Gate(_V, _ROWS, "meets"),
    "src/simcore/core/stimuli/schema.py::read_binding_table": Gate(_V, _ROWS, _REPEATED),
    "src/simcore/core/stimuli/schema.py::binding_table_from_document": Gate(_V, _FMT, "no input"),
    **{
        f"src/simcore/core/stimuli/schema.py::{n}": Gate(_V, _ROWS, "no input")
        for n in ("Cadence", "Pooling", "Tag", "StimulusRow", "row")
    },
    # a refusal's code and stage, from the code's own outcome, mapped to a receipt kind; an agent intent's apply
    # tick, refused at L_us < 1 or at an applied tick of 2**53
    "src/simcore/core/stimuli/receipts.py::receipt_kind": Gate(_V, _ROWS, "no input"),
    "src/simcore/core/stimuli/timing.py::apply_tick": Gate(_V, _ROWS, "meets"),
    "src/simcore/core/stimuli/receipts.py::logged_receipt": Gate(_V, _AGLOG, "no input"),
    # part 4 (O271, O272): record v2's pid, held to its grammar on every record line; a lane's name, read on every
    # tick line and header; log v2's header migrated to v3, its dropped hash seed checked, then held to v2's one form
    "src/simcore/core/intents.py::check_pid": Gate(_V, _AGLOG, "meets"),
    **{
        f"src/simcore/core/stimuli/lane_names.py::{n}": Gate(_V, _AGLOG, "meets")
        for n in ("LaneName", "LaneName.convert", "NpcLaneName", "NpcLaneName.convert", "lane_names")
    },
    **{
        f"src/simcore/core/stimuli/lane_names.py::{n}": Gate(_V, _AGLOG, "no input")
        for n in ("LaneName.bad", "NpcLaneName.bad", "per_npc")
    },
    "src/simcore/host/intent_log_v2.py::from_v2": Gate(_V, _LOG, "meets"),
    "src/simcore/host/intent_log_v2.py::to_v2": Gate(_V, _LOG, "no input"),
    "src/simcore/core/lines.py::Join.stamped": Gate(_V, _AGLOG, "meets"),  # each lane's name and key checked
    **{f"src/simcore/host/log_header.py::{n}": Gate(_V, _LOG, "no input") for n in ("Forms", "Header.forms")},
    "src/simcore/host/log_header.py::Header.standing": Gate(_V, _AGLOG, "no input"),
    **{
        f"src/simcore/host/lane_chains.py::{n}": Gate(_V, _AGLOG, "no input")
        for n in ("Chains.names", "Chains.saw", "moved")
    },
}
