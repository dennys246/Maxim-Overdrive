#!/usr/bin/env bash
# The pre-push gate (AGENTS.md, "Engineering standards"). Only `prepush: PASS <sha>` on a clean tree clears that
# commit for hand-off. It runs every tier (the resolution rule is a cross-tier claim), so expect about a minute.
#
#   scripts/prepush.sh                       # base: main if it exists, else origin/main
#   BASE=origin/main scripts/prepush.sh
#   PYTHON=/path/to/venv/bin/python scripts/prepush.sh   # a venv installed from this worktree (docs/agents_reference.md, Commands)
#   ALLOW_DIRTY=1 scripts/prepush.sh         # check work in progress; the result does not clear a hand-off
set -euo pipefail

cd "$(git rev-parse --show-toplevel)"

die() { printf 'prepush: FAIL: %s\n' "$*" >&2; exit 1; }
step() { printf '\n== %s\n' "$*"; }

# -- preconditions, all checked before a minute of tests ------------------------------------------------------------

# Other agents may be working in this repository right now (AGENTS.md, "Assume other agents are working"). Work happens
# on a branch in its own worktree under .worktrees/; the main checkout and main itself are the owner's. GitHub Actions
# runs in a fresh clone where no other session exists, so it is exempt, and the PASS line says the check was skipped.
SKIPPED=""
refuse_main_branch() {
  if [ "${GITHUB_ACTIONS:-}" = "true" ]; then
    SKIPPED=" (isolation check skipped: GitHub Actions)"
    return 0
  fi
  local branch git_dir common_dir
  branch="$(git symbolic-ref -q --short HEAD || true)"
  case "$branch" in
    main | master) die "HEAD is on $branch; work on a phaseN/<step> branch in its own worktree (git worktree add .worktrees/<name> -b phaseN/<step>)" ;;
  esac
  git_dir="$(cd "$(git rev-parse --git-dir)" && pwd -P)"
  common_dir="$(cd "$(git rev-parse --git-common-dir)" && pwd -P)"
  if [ "$git_dir" = "$common_dir" ]; then
    die "this is the main checkout, which is the owner's; run the gate from your worktree under .worktrees/"
  fi
}
refuse_main_branch

# Every local gate measures branch coverage and diff coverage. Only a GitHub Actions job on Python 3.12 may set
# PREPUSH_COVERAGE=off, and its PASS line says so (owner, O188).
COVERAGE=on
coverage_choice() {
  case "${PREPUSH_COVERAGE:-on}" in
    on) ;;
    off)
      [ "${GITHUB_ACTIONS:-}" = "true" ] || die "PREPUSH_COVERAGE=off: only a GitHub Actions job may skip coverage (O188); every local gate measures it"
      COVERAGE=off
      SKIPPED="$SKIPPED (coverage skipped: O188)" ;;
    *) die "PREPUSH_COVERAGE='${PREPUSH_COVERAGE}': it is on or off" ;;
  esac
}
coverage_choice

PY="${PYTHON:-.venv/bin/python}"
command -v "$PY" >/dev/null 2>&1 || die "no Python at '$PY'; create .venv (docs/agents_reference.md, Commands) or set PYTHON"
if ! "$PY" -c 'import maxim, ruff, mypy, diff_cover, pytest_cov, xdist, markdown_it, importlinter' 2>/dev/null; then
  PYV="$("$PY" -c 'import sys; print("%d.%d" % sys.version_info[:2])' 2>/dev/null || echo '<major.minor>')"
  # An editable install points the venv at one checkout, so installing into a venv another worktree shares re-points
  # it for every session. Only a venv inside this worktree is this session's to install into.
  case "$(cd "$(dirname "$PY")" && pwd -P)" in
    "$(pwd -P)"/*) die "'$PY' lacks the gate's tools; install with: $PY -m pip install -c constraints/py$PYV.txt -e '.[dev,maxim]'" ;;
    *) die "'$PY' lacks the gate's tools, and it is shared with other worktrees: don't install into it; make this worktree its own venv (python3.12 -m venv .venv && .venv/bin/pip install -c constraints/py3.12.txt -e '.[dev,maxim]')" ;;
  esac
fi

# Only a 3.12 gate may skip coverage (O188).
if [ "$COVERAGE" = off ]; then
  PYV="$("$PY" -c 'import sys; print("%d.%d" % sys.version_info[:2])')" || die "could not read the version of '$PY'"
  [ "$PYV" = "3.12" ] || die "PREPUSH_COVERAGE=off on Python $PYV: only a 3.12 gate may skip coverage (O188)"
fi

if [ -z "${BASE:-}" ]; then
  # origin/main first: PRs merge on GitHub, so a local `main` can sit at an old commit while every ratchet compares
  # against it. Only without a remote does the local branch serve.
  if git rev-parse --verify -q origin/main >/dev/null; then BASE=origin/main; else BASE=main; fi
fi
git rev-parse --verify -q "$BASE" >/dev/null || die "base '$BASE' is not a git ref (fetch it, or set BASE)"
MERGE_BASE="$(git merge-base "$BASE" HEAD)" || die "no merge base between $BASE and HEAD"

DIRTY="$(git status --porcelain)"
if [ -n "$DIRTY" ] && [ -z "${ALLOW_DIRTY:-}" ]; then
  printf '%s\n' "$DIRTY" >&2
  die "the tree has uncommitted changes, so a PASS would not describe HEAD (commit them, or ALLOW_DIRTY=1)"
fi

# -- the gate -------------------------------------------------------------------------------------------------------

step "dependencies match the lockfile (O32)"
"$PY" scripts/check_lock.py
if [ "${MAXIM_OVERDRIVE_UNLOCKED:-}" = "1" ]; then SKIPPED="$SKIPPED (lock check skipped: the drift job)"; fi
step "ruff lint"
"$PY" -m ruff check conftest.py src tests scripts spikes/slice spikes/slice2 spikes/specgen1b spikes/specgen1c
step "ruff format"
"$PY" -m ruff format --check conftest.py src tests scripts spikes/slice spikes/slice2 spikes/specgen1b spikes/specgen1c
step "mypy (strict on src and scripts; test bodies checked)"
"$PY" -m mypy
step "import contracts: game > host | verify > protocol > adapters > core, the sealed core, maxim only in the membrane (boundaries O24)"
# PYTHONPATH names this worktree's src/, so a venv whose editable install points at another checkout can't make the
# contracts read that checkout's code. No cache, so the gate writes nothing into the tree. importlinter.cli has no
# __main__ (`python -m importlinter.cli` exits 0 having checked nothing), so the command is called directly.
lint_imports() {
  PYTHONPATH="$PWD/src" "$PY" -c 'from importlinter.cli import lint_imports_command; lint_imports_command()' --no-cache
}
lint_imports
step "standards lint (TEMPORARY markers, pragmas, guard citations, home paths, size limits, coverage, size and digest-number ratchets against $BASE)"
"$PY" scripts/lint_standards.py --base "$BASE"

step "Godot client: pinned version, fresh import, every script loads, client tests (B6, CR-B1)"
"$PY" scripts/godot_check.py

step "Chrome: the pinned headless shell stage 1c's page tests run in (O198)"
"$PY" scripts/chrome.py

step "tests, every tier, the Godot fixtures and Chrome's pages, on every core; branch coverage $COVERAGE (floor in pyproject.toml)"
rm -f .coverage .coverage.* coverage.xml
# One worker per core (PYTEST_XDIST_AUTO_NUM_WORKERS sets fewer); loadgroup keeps each xdist_group on one worker: each
# Godot module has its own, so its fixture imports the client once. pytest-cov combines the workers' data before the
# report, so the floor and diff coverage read the whole suite. --durations names the slowest tests, so the next cut
# comes from a profile (dev velocity V1).
if [ "$COVERAGE" = on ]; then set -- --cov --cov-report=term --cov-report=xml:coverage.xml; else set --; fi
MAXIM_OVERDRIVE_CHROME=1 MAXIM_OVERDRIVE_GODOT=1 MAXIM_OVERDRIVE_ALL_TIERS=1 "$PY" -m pytest -q -p no:cacheprovider \
  -n auto --dist loadgroup --durations=30 "$@"

if [ "$COVERAGE" = on ]; then
  step "diff coverage: lines changed since ${MERGE_BASE:0:8} ($BASE) must be >= 95% covered"
  "$PY" -m diff_cover.diff_cover_tool coverage.xml --compare-branch="$BASE" --fail-under=95
fi

HEAD_SHA="$(git rev-parse --short=12 HEAD)"
# The base as this worktree last fetched it: the gate never fetches, so say which commit it compared against.
BASE_SAID="$BASE $(git rev-parse --short=12 "$BASE") of $(git log -1 --format=%cs "$BASE")"
# A step that wrote into the tree (a test leaving files behind) would make the PASS describe a different tree.
if [ "$(git status --porcelain)" != "$DIRTY" ]; then
  git status --porcelain >&2
  die "the gate changed the working tree while it ran; fix the step that writes there"
fi
if [ -n "$DIRTY" ]; then
  printf '\nprepush: PASS on a dirty tree (HEAD %s plus uncommitted changes; base %s); this does not clear a hand-off%s\n' "$HEAD_SHA" "$BASE_SAID" "$SKIPPED"
else
  printf '\nprepush: PASS %s (base %s)%s\n' "$HEAD_SHA" "$BASE_SAID" "$SKIPPED"
fi
