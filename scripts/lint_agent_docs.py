"""Standards check 11: one instructions file every provider reads, and the sealed set kept out of searches (O292).

``AGENTS.md`` is the one instructions file (AGENTS.md, "One instructions file"). A tool that finds another one, a
``CLAUDE.md`` or a ``GEMINI.md`` anywhere on its path, reads it instead of ``AGENTS.md`` or beside it, so no other
is in the tree, tracked, untracked or ignored (Claude Code loads a ``CLAUDE.local.md`` that a global gitignore
hides, and adds its Claude-only rules), but ``POINTER``: a root ``CLAUDE.md`` whose one line imports ``AGENTS.md``
for Claude Code, and nothing more. Names are compared case-folded, since macOS and Windows open ``claude.md`` for
``CLAUDE.md``, and read from git's list of names, so a file that isn't UTF-8 or a link to nothing is still seen.
``AGENTS.md`` stays under ``MAX_BYTES``, below the 32 KiB some tools load, and ends with ``MARKER``, which is how an
agent knows its copy was cut off. ``.ignore`` names the two folders the sealed spec-gen set lives in, and no ``!``
line in it or in ``.rgignore`` opens them again, so rg-based search tools skip them by default (AGENTS.md, "Sealed
sets stay unread"); ruff reads ``.ignore`` too, so it names only folders that hold no code. A wholly ignored folder
is seen as its own name, not its files, and a symlinked folder's files are named by their real paths or not at
all, so a file inside either escapes the check (B97).
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from pathlib import PurePosixPath

INSTRUCTIONS = "AGENTS.md"
MARKER = "End of AGENTS.md"
# 31 KiB: Codex loads 32 KiB by default, and the owner asked for about 1 KiB of headroom below it (2026-12-28, O292).
# The guards moved to docs/standards_guards.md to fit; reference text moves to docs/agents_reference.md, never a rule.
MAX_BYTES = 31_744
# Files another tool reads in place of, or beside, AGENTS.md, matched case-folded by name in any directory.
OTHER_INSTRUCTIONS = frozenset(
    name.casefold()
    for name in (
        "CLAUDE.md",
        "CLAUDE.local.md",
        "GEMINI.md",
        "AGENT.md",
        "AGENTS.override.md",
        ".cursorrules",
        ".windsurfrules",
        ".clinerules",
        ".rules",
        ".roorules",
        ".augment-guidelines",
        "copilot-instructions.md",
    )
)
# Path prefixes whose every file is another tool's instructions: Cursor's, Copilot's path instructions, Claude Code's
# own rules (which reach Claude alone), Cline's, Windsurf's, Antigravity's (and its legacy one), Kiro's steering,
# Roo's (`.roo/rules/`, its per-mode `.roo/rules-<mode>/` and `.roorules-<mode>` files), Continue's, Augment's, and
# Junie's guidelines, rules and playbook (not all of `.junie/`, which holds its other settings too), as each tool's
# own documentation named them on 2026-12-29 (agents_md delta 3, T3-6). A list like this is never complete: a tool
# that adds a folder needs a line here, and review is what notices it.
OTHER_INSTRUCTION_DIRS = (
    ".cursor/rules/",
    ".github/instructions/",
    ".claude/rules/",
    ".clinerules/",
    ".windsurf/rules/",
    ".agents/rules/",
    ".agent/rules/",
    ".kiro/steering/",
    ".roo/rules/",
    ".roo/rules-",
    ".continue/rules/",
    ".augment/rules/",
    ".roorules-",
    ".junie/guidelines",
    ".junie/rules/",
    ".junie/playbook.md",
)
# The one other file allowed: Claude Code reads CLAUDE.md in place of AGENTS.md, so the root keeps one that only
# imports it (owner, 2026-12-28, O292). A rule written here would reach Claude alone.
POINTER = "CLAUDE.md"
POINTER_TEXT = "@AGENTS.md\n"
IGNORE_FILE = ".ignore"
NEGATION_FILES = (".ignore", ".rgignore")
SEALED_DIRS = ("spikes/specgen1b/labels/", "spikes/specgen1b/runs/")


def _second_file(rel: str) -> bool:
    name = PurePosixPath(rel).name.casefold()
    folded = rel.casefold()
    return rel != POINTER and (
        name in OTHER_INSTRUCTIONS
        or (name == INSTRUCTIONS.casefold() and rel != INSTRUCTIONS)
        or any(folded.startswith(d) or f"/{d}" in folded for d in OTHER_INSTRUCTION_DIRS)
    )


def check_agent_docs(files: Mapping[str, str], names: Iterable[str]) -> list[str]:
    """AGENTS.md exists at the root alone, under its ceiling, ending with its marker; ``names``, every file git sees
    (tracked or untracked, readable or not), hold no other instructions file but the root pointer, which holds only
    its one line."""
    names = set(names)
    problems = [
        f"{rel}: a second instructions file; a tool that finds it reads it instead of {INSTRUCTIONS}, or beside it "
        "(O292)"
        for rel in sorted(names)
        if _second_file(rel)
    ]
    if POINTER in names and files.get(POINTER) != POINTER_TEXT:
        problems.append(f"{POINTER}: must hold the one line {POINTER_TEXT.strip()!r} and nothing more (O292)")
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


def _reopens(pattern: str) -> bool:
    """A ``!`` pattern that may match inside a sealed folder: it names one, a path inside one, or a glob that may."""
    path = pattern.lstrip("!").strip().lstrip("/")
    return any(path.startswith(d.rstrip("/")) or d.startswith(path.split("*")[0]) for d in SEALED_DIRS)


def check_sealed_ignore(files: Mapping[str, str]) -> list[str]:
    """``.ignore`` names each sealed folder on a line of its own, and no ``!`` line here or in ``.rgignore``, which
    rg reads after it, opens one again."""
    entries = {line.strip().strip("/") + "/" for line in files.get(IGNORE_FILE, "").splitlines() if line.strip()}
    problems = [
        f"{IGNORE_FILE}: must name /{folder} on a line of its own, so search tools skip the sealed set"
        for folder in SEALED_DIRS
        if folder not in entries
    ]
    for rel in NEGATION_FILES:
        problems += [
            f"{rel}:{n}: '{line.strip()}' opens a sealed folder to search tools again"
            for n, line in enumerate(files.get(rel, "").splitlines(), 1)
            if line.strip().startswith("!") and _reopens(line.strip())
        ]
    return problems
