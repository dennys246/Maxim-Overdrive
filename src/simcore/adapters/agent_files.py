"""The file gate for ``data/agents/`` (checklists "Formats and data", ST-S5): each file through its format, and the
directory as one ``AgentData`` with the rules across its files. A module of its own, so ``loaders.py`` doesn't grow;
it opens nothing itself and reads every file through ``loaders.read_yaml``, the one strict YAML reader."""

from __future__ import annotations

from simcore.adapters.loaders import DataPath, FilePath, read_yaml
from simcore.core.agent_data import (
    AGENT_STREAMS,
    THOUGHT_BUDGET,
    WORKER_LIMITS,
    AgentData,
    StreamKeys,
    ThoughtBudget,
    WorkerLimits,
)

__all__ = ["AGENT_FILES", "load_agent_data", "load_agent_streams", "load_thought_budget", "load_worker_limits"]

AGENT_FILES = ("worker.yaml", "thought_budget.yaml", "streams.yaml")  # bare names under data/agents/


def load_worker_limits(path: FilePath) -> WorkerLimits:
    """A worker's hard limits in the file at ``path``, at its format's version, or a ValueError saying why not."""
    return WorkerLimits.from_document(WORKER_LIMITS.read(read_yaml(path), f"agent worker limits {path}"))


def load_thought_budget(path: FilePath) -> ThoughtBudget:
    """The agent byte budgets in the file at ``path``, at their format's version, or a ValueError saying why not."""
    return ThoughtBudget.from_document(THOUGHT_BUDGET.read(read_yaml(path), f"agent thought budget {path}"))


def load_agent_streams(path: FilePath) -> StreamKeys:
    """The per-NPC stream keys in the file at ``path``, at their format's version, or a ValueError saying why not."""
    return StreamKeys.from_document(AGENT_STREAMS.read(read_yaml(path), f"agent streams {path}"))


def load_agent_data(directory: DataPath) -> AgentData:
    """``data/agents/`` at ``directory`` (a handle the game's data locator or ``loaders.existing_directory`` made), its
    three files each read by its gate, then held to the rules across them, or a ValueError saying why not."""
    worker, budget, streams = (directory / name for name in AGENT_FILES)
    return AgentData(load_worker_limits(worker), load_thought_budget(budget), load_agent_streams(streams))
