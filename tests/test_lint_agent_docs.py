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
    assert docs.check_agent_docs(files) == []
    assert docs.check_sealed_ignore(files) == []


def test_a_well_formed_file_alone_passes():
    assert docs.check_agent_docs({"AGENTS.md": GOOD}) == []


SECOND_FILES = (
    *("CLAUDE.md", "client/CLAUDE.md", "CLAUDE.local.md", "GEMINI.md", ".cursorrules", ".rules", "AGENT.md"),
    *(".github/copilot-instructions.md", "src/AGENTS.md"),
)


@pytest.mark.parametrize("rel", SECOND_FILES)
def test_a_second_instructions_file_anywhere_is_refused(rel):
    (finding,) = docs.check_agent_docs({"AGENTS.md": GOOD, rel: "x\n"})
    assert finding.startswith(f"{rel}: a second instructions file")


def test_a_missing_file_is_refused():
    assert docs.check_agent_docs({}) == ["AGENTS.md: missing; it is every agent's instructions file (O292)"]


def test_a_file_over_its_ceiling_is_refused():
    big = "x" * docs.MAX_BYTES + "\nEnd of AGENTS.md\n"
    (finding,) = docs.check_agent_docs({"AGENTS.md": big})
    assert f"over its ceiling of {docs.MAX_BYTES}" in finding


@pytest.mark.parametrize("text", ["# AGENTS.md\n\nRules.\n", "", "End of AGENTS.md\nmore\n"])
def test_a_file_that_does_not_end_with_its_marker_is_refused(text):
    (finding,) = docs.check_agent_docs({"AGENTS.md": text})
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
