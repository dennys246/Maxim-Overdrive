"""The gate registry's rows for the agent line (agent_channel.md; agents part 2 onward), so no part grows
``gate_rows.py``: ``lint_gates.py`` merges them with its table and refuses a row both define. Part 2's are
``data/agents/``'s gate and formats, and the worker's own gate, its argv and its surroundings (agent_channel.md §1);
the channel's codec is part 3's.
"""

from __future__ import annotations

from gate_row import Gate

_V = "validation"
_DATA = "tests/test_agents_worker_data.py"
_SEAL = "tests/test_agents_worker_seal.py"
_UNITS = "tests/test_agents_worker_units.py"
_FMT = "tests/test_formats.py"

AGENT_GATE_MODULES = (
    "src/simcore/adapters/agent_files.py",
    "src/simcore/core/agent_data.py",
    "src/simcore/host/agent_worker.py",
    "src/simcore/host/agent_channel.py",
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
}
