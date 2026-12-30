"""scripts/lint_agent_docs.py: AGENTS.md is every provider's one instructions file, and the sealed set is kept out of
search tools (O292). Every refusal has its own case, and the repository's own tree passes.
"""

from __future__ import annotations

import pytest

from tests._records import ROOT
from tests._records import _load as _load_script

docs = _load_script("lint_agent_docs")
gitfiles = _load_script("lint_repo")

GOOD = "# AGENTS.md\n\nRules.\n\nEnd of AGENTS.md\n"
IGNORE = "# why\n/spikes/specgen1b/labels/\nspikes/specgen1b/runs\n"


def test_the_repository_passes_both_checks():
    files = gitfiles.tracked_text_files(ROOT)
    assert docs.check_agent_docs(files, gitfiles.repository_names(ROOT, ignored=True)) == []
    assert docs.check_sealed_ignore(files) == []


def test_a_well_formed_file_alone_passes():
    assert docs.check_agent_docs({"AGENTS.md": GOOD}, ["AGENTS.md"]) == []


SECOND_FILES = (
    *("client/CLAUDE.md", "CLAUDE.local.md", "GEMINI.md", ".cursorrules", ".rules", "AGENT.md"),
    *(".github/copilot-instructions.md", "src/AGENTS.md", "claude.md", "Claude.MD", "client/agents.md"),
    *("AGENTS.override.md", "docs/AGENTS.override.md", ".cursor/rules/a.mdc", ".github/instructions/a.instructions.md"),
    *(".claude/rules/a.md", ".clinerules/a.md", ".windsurf/rules/a.md", ".claude/CLAUDE.md"),
    *(".agents/rules/a.md", ".agent/rules/a.md", ".kiro/steering/a.md", ".roo/rules/a.md", ".roo/rules-code/a.md"),
    *(".continue/rules/a.md", ".augment/rules/a.md", ".junie/guidelines.md", ".roorules", ".augment-guidelines"),
    *(".roorules-code", "x/.roorules-architect", ".junie/guidelines/a.md", ".junie/rules/a.md", ".junie/playbook.md"),
)


@pytest.mark.parametrize("rel", SECOND_FILES)
def test_a_second_instructions_file_anywhere_is_refused(rel):
    (finding,) = docs.check_agent_docs({"AGENTS.md": GOOD}, ["AGENTS.md", rel])
    assert finding.startswith(f"{rel}: a second instructions file")


def test_the_root_pointer_holding_its_one_line_passes():
    files = {"AGENTS.md": GOOD, "CLAUDE.md": "@AGENTS.md\n"}
    assert docs.check_agent_docs(files, ["AGENTS.md", "CLAUDE.md"]) == []


@pytest.mark.parametrize(
    "text", ["@AGENTS.md\nRule only Claude sees.\n", "@AGENTS.md", "# Rules\n@AGENTS.md\n", "", None]
)
def test_a_root_pointer_holding_anything_more_or_less_is_refused(text):
    """A second line would be a rule only Claude reads; None is a UTF-16 file or a link to nothing, which git lists
    but no text reader holds."""
    files = {"AGENTS.md": GOOD} | ({} if text is None else {"CLAUDE.md": text})
    (finding,) = docs.check_agent_docs(files, ["AGENTS.md", "CLAUDE.md"])
    assert finding == "CLAUDE.md: must hold the one line '@AGENTS.md' and nothing more (O292)"


def test_a_root_pointer_spelled_in_another_case_is_a_second_file():
    files = {"AGENTS.md": GOOD, "claude.md": "@AGENTS.md\n"}
    (finding,) = docs.check_agent_docs(files, ["AGENTS.md", "claude.md"])
    assert finding.startswith("claude.md: a second instructions file")


def test_a_folder_whose_name_only_resembles_another_tools_is_not_refused():
    assert (
        docs.check_agent_docs(
            {"AGENTS.md": GOOD},
            [
                "AGENTS.md",
                "docs/cursor/rules.md",
                "x/.cursor/notes.md",
                ".junie/mcp/mcp.json",
                ".roo/rulesbook.md",
                ".roo/mcp.json",
            ],
        )
        == []
    )


def test_a_missing_file_is_refused():
    assert docs.check_agent_docs({}, []) == ["AGENTS.md: missing; it is every agent's instructions file (O292)"]


def test_the_ceiling_leaves_a_kib_below_what_codex_loads():
    """Codex loads 32 KiB of AGENTS.md by default; the owner asked for about 1 KiB of headroom (O292)."""
    assert docs.MAX_BYTES <= 32 * 1024 - 1024


@pytest.mark.parametrize(("extra", "refused"), [(0, False), (1, True)])
def test_the_ceiling_is_exact(extra, refused):
    """A file of exactly MAX_BYTES passes and one byte more is refused (agents_md delta 1, Executor F3)."""
    marker = "\nEnd of AGENTS.md\n"
    text = "x" * (docs.MAX_BYTES + extra - len(marker)) + marker
    assert len(text.encode()) == docs.MAX_BYTES + extra
    assert bool(docs.check_agent_docs({"AGENTS.md": text}, ["AGENTS.md"])) is refused


def test_a_file_over_its_ceiling_is_refused():
    big = "x" * docs.MAX_BYTES + "\nEnd of AGENTS.md\n"
    (finding,) = docs.check_agent_docs({"AGENTS.md": big}, ["AGENTS.md"])
    assert f"over its ceiling of {docs.MAX_BYTES}" in finding


@pytest.mark.parametrize("text", ["# AGENTS.md\n\nRules.\n", "", "End of AGENTS.md\nmore\n"])
def test_a_file_that_does_not_end_with_its_marker_is_refused(text):
    (finding,) = docs.check_agent_docs({"AGENTS.md": text}, ["AGENTS.md"])
    assert "its last line must be 'End of AGENTS.md'" in finding


def test_the_ignore_file_naming_both_folders_passes_with_or_without_slashes():
    assert docs.check_sealed_ignore({".ignore": IGNORE}) == []


@pytest.mark.parametrize(
    ("text", "missing"),
    [
        ("/spikes/specgen1b/labels/\n", ["runs"]),
        ("/spikes/specgen1b/\n", ["labels", "runs"]),  # the whole tree would also hide its code from ruff
        ("", ["labels", "runs"]),
    ],
)
def test_an_ignore_file_missing_a_sealed_folder_is_refused(text, missing):
    found = docs.check_sealed_ignore({".ignore": text} if text else {})
    assert [f.split(" must name /spikes/specgen1b/")[1].split("/")[0] for f in found] == missing


@pytest.mark.parametrize("rel", [".ignore", ".rgignore"])
@pytest.mark.parametrize(
    "line", ["!/spikes/specgen1b/labels/", "!spikes/specgen1b/runs/x.jsonl", "!spikes/specgen1b/", "!*.jsonl"]
)
def test_a_negation_that_opens_a_sealed_folder_is_refused(rel, line):
    files = {".ignore": IGNORE} | ({rel: IGNORE + line + "\n"} if rel == ".ignore" else {rel: line + "\n"})
    (finding,) = docs.check_sealed_ignore(files)
    assert finding.startswith(f"{rel}:")
    assert "opens a sealed folder to search tools again" in finding


def test_a_negation_elsewhere_in_the_tree_is_not_refused():
    assert docs.check_sealed_ignore({".ignore": IGNORE + "!docs/keep.md\n", ".rgignore": "!src/x.py\n"}) == []
