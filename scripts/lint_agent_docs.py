"""Standards check 11: one instructions file every provider reads, and the sealed set kept out of searches (O292).

``AGENTS.md`` is the one instructions file (AGENTS.md, "One instructions file"). A tool that finds another one, a
``CLAUDE.md`` or a ``GEMINI.md`` anywhere on its path, reads that instead and never sees the rules, so no other is
tracked anywhere. ``AGENTS.md`` stays under ``MAX_BYTES`` and ends with ``MARKER``: some tools load only the first
32 KiB, and the marker is how an agent knows its copy was cut off. ``.ignore`` names the two folders the sealed
spec-gen set lives in, so rg-based search tools skip them by default (AGENTS.md, "Sealed sets stay unread"); ruff
reads ``.ignore`` too, so it names only folders that hold no code.
"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import PurePosixPath

INSTRUCTIONS = "AGENTS.md"
MARKER = "End of AGENTS.md"
# 36 KiB. Codex loads 32 KiB by default; the file was 34,380 bytes when it moved (O292), and the marker covers the
# rest. Lower it when the file shrinks; raising it is the owner's decision.
MAX_BYTES = 36_864
# Files another tool reads in place of AGENTS.md, matched by name in any directory.
OTHER_INSTRUCTIONS = frozenset(
    {
        "CLAUDE.md",
        "CLAUDE.local.md",
        "GEMINI.md",
        "AGENT.md",
        ".cursorrules",
        ".windsurfrules",
        ".clinerules",
        ".rules",
        "copilot-instructions.md",
    }
)
IGNORE_FILE = ".ignore"
SEALED_DIRS = ("spikes/specgen1b/labels/", "spikes/specgen1b/runs/")


def check_agent_docs(files: Mapping[str, str]) -> list[str]:
    """AGENTS.md exists at the root alone, under its ceiling, ending with its marker; no other instructions file."""
    problems = [
        f"{rel}: a second instructions file; a tool that finds it reads it instead of {INSTRUCTIONS} (O292)"
        for rel in sorted(files)
        if PurePosixPath(rel).name in OTHER_INSTRUCTIONS
        or (PurePosixPath(rel).name == INSTRUCTIONS and rel != INSTRUCTIONS)
    ]
    text = files.get(INSTRUCTIONS)
    if text is None:
        return [*problems, f"{INSTRUCTIONS}: missing; it is every agent's instructions file (O292)"]
    size = len(text.encode("utf-8"))
    if size > MAX_BYTES:
        problems.append(
            f"{INSTRUCTIONS}: {size} bytes, over its ceiling of {MAX_BYTES}; move reference text to "
            "docs/agents_reference.md, never a rule"
        )
    lines = text.rstrip("\n").splitlines()
    if not lines or lines[-1] != MARKER:
        problems.append(f"{INSTRUCTIONS}: its last line must be '{MARKER}', so an agent can tell a cut-off copy")
    return problems


def check_sealed_ignore(files: Mapping[str, str]) -> list[str]:
    """``.ignore`` names each sealed folder on a line of its own, so rg-based tools never search it by default."""
    entries = {line.strip().strip("/") + "/" for line in files.get(IGNORE_FILE, "").splitlines() if line.strip()}
    return [
        f"{IGNORE_FILE}: must name /{folder} on a line of its own, so search tools skip the sealed set"
        for folder in SEALED_DIRS
        if folder not in entries
    ]
