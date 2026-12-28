"""Determinism: the same scene, grid spacing and actions give bit-identical state on the same machine.

Replays, saves, bug reports and Maxim cradles all depend on it (CLAUDE.md, "Determinism"). Across machines only the
outcome class is promised, as under the resolution rule.
"""

from __future__ import annotations

import ast
import hashlib
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from maxim_overdrive import data
from simcore.adapters.sem.bridge import region_parts
from simcore.core.config import T3
from simcore.core.intents import Ignite, Strike
from simcore.core.scene import Box, Cylinder, Scene
from simcore.core.simulation import SimConfig, Simulation
from tests._fuel import SIX_STICKS, fuelled_documents
from tests._log import DX_M, recorded
from tests._sim import SteppingPort, make, no_needs, physics_steps, record, world_of
from tests._testroots import root_test_files, spike_roots
from tests.conftest import FAST_SPACINGS

LIMITS = data.action_limits()
MATERIALS = data.materials()

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"

SCENE = Scene(
    (3.0, 3.0, 2.0),
    (Box((1.2, 1.2, 0), (1.8, 1.8, 0.6), "wood", "crate"), Box((0, 0, 0), (0.6, 3.0, 2.0), "concrete", "wall")),
)
RUN_S = 180.0  # the 30 six-second turns this scenario ran before PR 4a retired the turn
FIRE_W = 500_000.0  # hot enough that the crate degrades and loses cells within RUN_S, at every fast grid spacing
IGNITE = Ignite(power_w=FIRE_W, radius_m=0.3)
STRIKE = Strike(energy_j=2.0e7, sigma_m=0.2, point_m=None)

# Determinism is a property of code paths, not of cell size: the fast tiers run the same code as max, and max would
# add about 50 s to every pre-push for no new path.
fast_spacings = pytest.mark.parametrize("dx_m", FAST_SPACINGS)


def run(dx_m: float) -> Simulation:
    """Fire on the crate and a strike on the wall at tick 1: heat, thermal degradation, thermal and mechanical
    destruction, for RUN_S world seconds."""
    sim = make(SCENE, MATERIALS, dx_m=dx_m, limits=LIMITS)
    report = sim.step([record(IGNITE, "crate", tick=1, actor=1), record(STRIKE, "wall", tick=1, actor=2)])
    assert all(o.success for o in report.outcomes)
    physics_steps(sim, round(RUN_S / sim.config.physics_seconds))
    return sim


def digest(sim: Simulation) -> str:
    """Everything the next tick depends on: cells, regions (in insertion order), the debris, sources, the clock and the
    frame."""
    h = hashlib.sha256()
    w = world_of(sim)
    g = w.grid
    for arr in (g.material, g.original_material, g.integrity, g.temperature):
        h.update(arr.tobytes())
    for name, region in g.regions.items():
        mask = region.cells
        h.update(name.encode())
        h.update(mask.tobytes())
        h.update(f"{region.footprint}{region.solid}".encode())  # where fires land and what a strike reaches
    h.update(repr(g.debris).encode())  # the debris pool and its air fill: the books destruction keeps (round 1, D3)
    for name, src in w.sources.items():
        h.update(f"{name}{src.point_m}{src.radius_m}{src.power_w}".encode())
    h.update(f"{sim.tick} {sim.frames.latest.tick} {sim.frames.latest.time_s!r}".encode())
    return h.hexdigest()


@fast_spacings
def test_the_scenario_exercises_burning(dx_m):
    """Guard on the guard: if the fire stops reaching degradation, the determinism tests below test too little."""
    sim = run(dx_m)
    sensors, _ = region_parts(SteppingPort(sim), sim.frames, "crate")
    assert sensors["integrity"].value() < 0.9  # thermal degradation ran
    g = world_of(sim).grid
    original_crate = g.regions["crate"].cells & (g.original_material != 0)
    assert (original_crate & ~g.solid).any()  # and destroyed crate cells


# The fixed physics step (sim_core.md §8): on shipped data stability's bound (240, 60 and 15 s at 0.2, 0.1 and 0.05 m)
# is longer than any step, so each step takes substep_refine substeps, 1 in shipped play. This replaced TURN_SUBSTEPS,
# the retired floor's per-turn 4, 16 and 64, in PR 3's recorded digest break (§12; tests/test_laws.py shows the break
# is the floor and nothing else). A golden digest isn't committed: only the outcome class is promised across machines.
@fast_spacings
@pytest.mark.parametrize("refine", [1, 4])
def test_each_physics_step_takes_refine_substeps_on_shipped_data(dx_m, refine):
    sim = make(SCENE, MATERIALS, dx_m=dx_m, limits=LIMITS, config=SimConfig(substep_refine=refine))
    assert sim.step([record(IGNITE, "crate", tick=1)]).outcomes[0].success
    assert [r.substeps for r in physics_steps(sim, 3)] == [refine] * 3


@fast_spacings
def test_two_runs_are_bit_identical(dx_m):
    assert digest(run(dx_m)) == digest(run(dx_m))


def seeded(scenario: str, dx_m: float) -> str:
    """What the hash-seed test compares: the cell scenario's `digest`, or the scripted bodies session's per-tick
    `TickReport.digest`s (`tests/_log.py`, the v2 golden's records), which reach what `digest` doesn't, the bodies,
    items, pilots and lifecycle lines (PR 2 review, S2), on the session's own 0.2 m grid."""
    if scenario == "cells":
        return digest(run(dx_m))
    if scenario == "fuel":
        return fuel_digest(dx_m)
    _, reports = recorded()
    return " ".join(r.digest.hex() for r in reports)


def fuel_digest(dx_m: float) -> str:
    """The fuel store a world builds from documents with six sticks, every column's shape, dtype and bytes: no tick
    digest covers the fuel until raw-4 (Determinism review Do1). Plant: the fuel requests ordered through a set of
    their regions in `scene_fuel.requests`, and a seed disagrees (red)."""
    docs = fuelled_documents(SIX_STICKS)
    fuel = Simulation.from_documents(docs, dx_m=dx_m, config=T3, needs=no_needs(T3)).checkpoint().fuel
    assert fuel is not None
    assert fuel.tables.objects_count == len(SIX_STICKS)
    h = hashlib.sha256()
    for table in (fuel.tables.objects, fuel.tables.segments, fuel.tables.nodes):
        for name, column in table.items():
            h.update(f"{name}{column.shape}{column.dtype.str}".encode())
            h.update(column.tobytes())
    return h.hexdigest()


@pytest.mark.parametrize(
    ("scenario", "dx_m"), [*(("cells", dx) for dx in FAST_SPACINGS), ("bodies", DX_M), ("fuel", DX_M)], ids=str
)
def test_runs_in_processes_with_different_hash_seeds_agree(scenario, dx_m):
    """Catches state that depends on PYTHONHASHSEED (iterating a set of names, a builtin ``hash``), which one process
    cannot see. Plant (bodies): a joined body's facing from ``hash(body_key)`` in `stage2.join`, and a seed disagrees
    (red). It compares digests only, so the order of a tick's events, which no digest member holds, is not covered:
    iterating the bodies through a set of their keys in `motion.step` stays green (Determinism delta S-1)."""
    here = seeded(scenario, dx_m)
    code = f"from tests.test_determinism import seeded; print(seeded({scenario!r}, {dx_m!r}))"
    for seed in ("0", "3", "4"):
        env = {**os.environ, "PYTHONHASHSEED": seed, "PYTHONPATH": f"{ROOT / 'src'}{os.pathsep}{ROOT}"}
        out = subprocess.run(
            [sys.executable, "-c", code], cwd=ROOT, env=env, capture_output=True, text=True, check=True
        )
        assert out.stdout.strip() == here, f"PYTHONHASHSEED={seed}"


# -- the static half: no hidden sources of nondeterminism ------------------------------------------------------------

# Randomness, when it arrives, comes from one seeded numpy Generator owned by World; time comes from Simulation.step.
# The scan reads the syntax tree, so comments, strings, spacing, line breaks and aliases can't hide a call, and
# f-string expressions are checked on every Python version.
BANNED_MODULES = {
    "random": "the stdlib global RNG",
    "secrets": "OS entropy",
    "uuid": "OS entropy",
    "time": "the wall clock",
    "datetime": "the wall clock",
    "timeit": "the wall clock",
}
# The sealed core's banned list (boundaries §3), the one list both checks read: pyproject.toml's sealed-core import
# contract must equal it (tests/test_tooling_config.py), and the core's own scan below refuses the same imports. It
# extends BANNED_MODULES, which holds everywhere, with what only the core gives up: the OS, file IO, logging,
# concurrency, the network, ctypes and Maxim.
SEALED_CORE_BANNED = frozenset(BANNED_MODULES) | {
    "zoneinfo",
    "os", "importlib", "sys", "platform", "locale", "signal", "gc", "weakref", "ctypes",
    "pathlib", "io", "yaml", "json", "tempfile", "shutil", "glob", "pickle", "marshal", "shelve", "dbm", "sqlite3",
    "mmap", "logging", "builtins", "codecs", "fileinput", "linecache", "tokenize", "zipfile", "tarfile", "gzip",
    "bz2", "lzma",
    "threading", "_thread", "asyncio", "concurrent", "multiprocessing", "subprocess", "queue", "sched",
    "socket", "select", "selectors", "ssl", "http", "urllib", "websockets",
    "maxim",
}  # fmt: skip
# What imports can't show (§3): builtins that read files, import by name or run text as code, named in any way (a
# call, an alias such as ``f = open``, ``getattr(builtins, ...)`` or ``__builtins__``); and numpy's and scipy's file
# IO, since the core imports both. The core uses none of them.
CORE_BANNED_BUILTINS = {"open", "__import__", "exec", "eval", "input", "compile", "getattr", "__builtins__"}
NUMPY_FILE_IO = {"load", "save", "savez", "savez_compressed", "fromfile", "memmap", "loadtxt", "savetxt", "genfromtxt"}
NUMPY_NAMES = {"np", "numpy"}
CORE = "simcore/core"
NUMPY_RANDOM_ALLOWED = {"default_rng", "Generator", "SeedSequence", "PCG64", "Philox"}  # seeded construction only
# Philox is Overdrive's per-NPC streams' bit generator alone (npcs_and_sem.md §3.4; checklists "Determinism" ST-S3):
# named anywhere else, the scan refuses it, so the World's generator stays PCG64.
PHILOX_SITES = {"src/simcore/adapters/agents/streams.py", "tests/test_agents_worker_streams.py"}
SEEDED_CONSTRUCTORS = {"default_rng", "PCG64", "Philox", "SeedSequence"}
# Package-qualified directories or files under src/ that may read the clock or OS entropy because nothing they read
# reaches the world (docs/standards_backlog.md B14). The per-launch tokens draw from secrets and only admit sessions;
# the rest of the host stays scanned, since its pacing loop will feed the world.
NOT_SIMULATION: set[str] = {
    "simcore/host/tokens.py",
    # the agent line's one injected host wall clock (npcs_and_sem.md §1; inference_placement.md §6.4): the worker's
    # and the gateway's ceilings read it; only the host's channel imports it (contract agents-clock-is-the-hosts)
    "simcore/adapters/agents/clock.py",
}
# Non-vacuity: the scan must reach the turn loop and the laws, wherever a move puts them (boundaries §11.2, W14).
MUST_SCAN = {
    "simcore/core/world.py",
    "simcore/core/heat.py",
    "simcore/core/damage/loads.py",
    "simcore/core/damage/thermal.py",
    "simcore/core/damage/strike.py",
    "simcore/core/applier.py",
}


def _dotted(node: ast.AST) -> str | None:
    """``np.random.rand`` for an attribute chain on a name, else None."""
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        return ".".join([node.id, *reversed(parts)])
    return None


def _import_findings(node: ast.Import | ast.ImportFrom) -> list[str]:
    modules = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""]
    out = [f"imports {m}: {BANNED_MODULES[m.split('.')[0]]}" for m in modules if m.split(".")[0] in BANNED_MODULES]
    numpy_random = any(m.startswith("numpy.random") for m in modules) or (
        isinstance(node, ast.ImportFrom) and node.module == "numpy" and any(a.name == "random" for a in node.names)
    )
    if numpy_random:
        out.append("imports numpy.random: use the World's Generator")
    return out


def _name_findings(dotted: str) -> list[str]:
    parts = dotted.split(".")
    out = []
    if parts[0] in BANNED_MODULES and len(parts) > 1:
        out.append(f"uses {dotted}: {BANNED_MODULES[parts[0]]}")
    if parts[0] in ("np", "numpy") and parts[1:2] == ["random"] and parts[2:3] and parts[2] not in NUMPY_RANDOM_ALLOWED:
        out.append(f"uses {dotted}: numpy's global RNG")
    if dotted in ("os.urandom", "date.today") or parts[-1] == "SystemRandom":
        out.append(f"uses {dotted}: OS entropy or the wall clock")
    return out


def _call_findings(node: ast.Call) -> list[str]:
    name = _dotted(node.func) or ""
    out = []
    if name == "hash":
        out.append("calls builtin hash (randomized per process by PYTHONHASHSEED)")
    if name.split(".")[-1] in SEEDED_CONSTRUCTORS and not node.args and not node.keywords:
        out.append(f"calls {name}() with no seed (seeded from OS entropy)")
    return out


def _bodies(path: Path, tree: ast.Module, table: dict[str, set[str]]) -> dict[str, ast.FunctionDef]:
    """The module-level functions ``table`` names for ``path``; a named function the module lacks fails, so an entry
    can't outlive the code it names."""
    named = table.get(path.as_posix(), set())
    found = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in named}
    assert set(found) == named, f"{path}: {sorted(named - set(found))} named in the scan's tables, which it lacks"
    return found


def _inside(functions: dict[str, ast.FunctionDef]) -> set[int]:
    return {id(inner) for f in functions.values() for stmt in f.body for inner in ast.walk(stmt)}


def _clock_shape(path: Path, f: ast.FunctionDef) -> list[str]:
    """An exempt clock's body is a docstring, ``import time`` and ``return time.<clock>()``, nothing else, so it can
    neither hand the clock out (a global, the function itself) nor reach another hidden source (review D-2)."""
    for stmt in f.body:
        doc = isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant)
        imp = isinstance(stmt, ast.Import) and [a.name for a in stmt.names] == ["time"]
        ret = (
            isinstance(stmt, ast.Return) and isinstance(stmt.value, ast.Call) and not stmt.value.args
            and _dotted(stmt.value.func) in EXEMPT_CLOCKS
        )  # fmt: skip
        if not (doc or imp or ret):
            return [f"{path}:{stmt.lineno}: the exempt clock {f.name} does more than read {sorted(EXEMPT_CLOCKS)}"]
    return []


def _imported_module(path: Path, node: ast.ImportFrom) -> str:
    """The absolute name an import reads, a relative one resolved against the file's package under ``spikes/``
    (``from .host import *`` in spikes/specgen1c/calls.py is specgen1c.host; delta 3, D3-4)."""
    if not node.level:
        return node.module or ""
    parts = path.parent.parts
    package = parts[1:] if parts[:1] == ("spikes",) else parts  # a spike's import root is spikes/
    if node.level > len(package):
        return ""  # above the import root: Python refuses it (delta 4, NIT 5)
    base = package[: len(package) - node.level + 1]
    return ".".join([*base, *([node.module] if node.module else [])])


def _clock_references(path: Path, tree: ast.Module, allowed: set[int]) -> list[str]:
    """Each reach of an exempt clock outside the sites ``SPIKE_HOST_CALLERS`` names: ``host.wall_clock``, an import
    of it or a star import of its module, or, in its own module, its bare name (``call`` calling it: review D-2).
    A name spelled as a string (``getattr``, ``vars``) is deliberate evasion, which this scan doesn't guard
    (docs/code_review.md's threat model for the input lint)."""
    names = {n for table in SPIKE_HOST_FUNCTIONS.values() for n in table}
    own = SPIKE_HOST_FUNCTIONS.get(path.as_posix(), set())
    # an exempt module's import name: spikes/specgen1c/host.py is specgen1c.host (delta 2, W2-5 and Exec SF-3)
    hosts = {Path(p).with_suffix("").relative_to("spikes").as_posix().replace("/", ".") for p in SPIKE_HOST_FUNCTIONS}
    out = []
    for node in ast.walk(tree):
        hit = (
            (isinstance(node, ast.Attribute) and node.attr in names)
            or (isinstance(node, ast.ImportFrom) and any(
                a.name in names or (a.name == "*" and _imported_module(path, node) in hosts) for a in node.names))
            or (isinstance(node, ast.Name) and node.id in own)
        )  # fmt: skip
        if hit and id(node) not in allowed:
            out.append(f"{path}:{getattr(node, 'lineno', 0)}: reaches an exempt clock outside SPIKE_HOST_CALLERS")
    return out


def _exempt_nodes(path: Path, tree: ast.Module) -> tuple[set[int], list[str]]:
    """The nodes the hidden-sources scan skips (the exempt clocks' bodies) and what the exemption's own rules find."""
    clocks = _bodies(path, tree, SPIKE_HOST_FUNCTIONS)
    callers = _bodies(path, tree, SPIKE_HOST_CALLERS)
    hits = [h for f in clocks.values() for h in _clock_shape(path, f)]
    return _inside(clocks), hits + _clock_references(path, tree, _inside(clocks) | _inside(callers))


def findings(path: Path, source: str) -> list[str]:
    tree = ast.parse(source)
    # Judge only the outermost attribute of a chain, so np.random.rand is one finding, not three.
    inner = {id(n.value) for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
    exempt, out = _exempt_nodes(path, tree)
    for node in ast.walk(tree):
        if id(node) in exempt:
            continue
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            hits = _import_findings(node)
        elif isinstance(node, (ast.Attribute, ast.Name)) and id(node) not in inner:
            hits = _name_findings(_dotted(node) or "")
        elif isinstance(node, ast.Call):
            hits = _call_findings(node)
        else:
            hits = []
        out += [f"{path}:{getattr(node, 'lineno', 0)}: {h}" for h in hits]
    return out + _philox_findings(path, tree)


def _philox_findings(path: Path, tree: ast.AST) -> list[str]:
    """Philox named outside Overdrive's per-NPC streams (``PHILOX_SITES``), as an attribute or a bare name."""
    if path.as_posix() in PHILOX_SITES:
        return []
    lines = sorted(
        {n.lineno for n in ast.walk(tree) if (isinstance(n, ast.Attribute) and n.attr == "Philox")}
        | {n.lineno for n in ast.walk(tree) if (isinstance(n, ast.Name) and n.id == "Philox")}
    )
    return [f"{path}:{line}: names Philox outside Overdrive's per-NPC streams" for line in lines]


# asyncio's clock in src/ (review D1, delta D1): a sleep, a timeout or the loop, whose time() is monotonic wall time,
# which a pacing loop could feed the world. Seen by module spelling (asyncio.sleep, from asyncio import sleep, a
# submodule, getattr on the module) and by the loop's own handles on any value (connection.loop.time(),
# server.get_loop(), call_later). The host's handshake deadline is the one use: one wait_for in server.py, which
# admits a connection, and a join is a logged event (boundaries §6). Tests may bound a wait with them.
ASYNC_CLOCK = {
    "sleep", "wait_for", "wait", "timeout", "timeout_at", "Timeout", "as_completed", "get_running_loop",
    "get_event_loop", "new_event_loop", "events", "tasks", "timeouts",
}  # fmt: skip
# websockets' connection.latency is a measured round trip: wall time, which lag compensation could take as a tick
LOOP_HANDLES = {"loop", "_loop", "get_loop", "call_later", "call_at", "time", "latency"}
ASYNC_CLOCK_ALLOWED = {"src/simcore/host/server.py": {"wait_for": 1}}


def _asyncio_aliases(tree: ast.Module) -> set[str]:
    imports = (a for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names)
    return {(a.asname or a.name).split(".")[0] for a in imports if a.name.split(".")[0] == "asyncio"}


def _asyncio_names(tree: ast.Module) -> list[tuple[int, str]]:
    """(line, name) for each name ``tree`` takes from asyncio: imported, a submodule, an attribute, a getattr."""
    aliases = _asyncio_aliases(tree)
    out: list[tuple[int, str]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[0] == "asyncio":
            out += [(node.lineno, n) for n in [*(node.module or "").split(".")[1:], *(a.name for a in node.names)]]
        elif isinstance(node, ast.Import):
            out += [
                (node.lineno, n) for a in node.names if a.name.startswith("asyncio.") for n in a.name.split(".")[1:]
            ]
        elif isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id in aliases:
            out.append((node.lineno, node.attr))
        elif isinstance(node, ast.Call) and _dotted(node.func) == "getattr" and len(node.args) > 1:
            target, name = node.args[0], node.args[1]
            if isinstance(target, ast.Name) and target.id in aliases and isinstance(name, ast.Constant):
                out.append((node.lineno, str(name.value)))
    return out


def async_clock_findings(path: Path, source: str) -> list[str]:
    """Each use of asyncio's clock in ``source``, but the uses ``ASYNC_CLOCK_ALLOWED`` counts for ``path``."""
    tree = ast.parse(source)
    allowed = dict(ASYNC_CLOCK_ALLOWED.get(path.as_posix(), {}))
    out = []
    for line, name in _asyncio_names(tree):
        if name in ASYNC_CLOCK and allowed.get(name, 0) > 0:
            allowed[name] -= 1
        elif name in ASYNC_CLOCK:
            out.append(f"{path}:{line}: uses asyncio.{name}: the loop's clock")
    handles = [n for n in ast.walk(tree) if isinstance(n, ast.Attribute) and n.attr in LOOP_HANDLES]
    out += [f"{path}:{n.lineno}: reaches .{n.attr}: the event loop, whose time() is the wall clock" for n in handles]
    return out


def scan_hits(files: dict[Path, str]) -> list[str]:
    """The main scan over ``files`` (absolute path to source): src/ modules held to ``src_findings``, the rest to
    ``findings``. One function, so a test can hold the main scan to the asyncio half."""
    return [
        f
        for p, s in files.items()
        for f in (src_findings if p.is_relative_to(SRC) else findings)(p.relative_to(ROOT), s)
    ]


def src_findings(path: Path, source: str) -> list[str]:
    """What the scan holds a src/ module to: the hidden sources everywhere, and asyncio's clock."""
    return findings(path, source) + async_clock_findings(path, source)


def _simulated(path: Path) -> bool:
    rel = path.relative_to(SRC).as_posix()
    return not any(rel == d or rel.startswith(d + "/") for d in NOT_SIMULATION)


# A spike's host side paces to the wall clock and makes launch tokens, as simcore/host does; the rest of a spike the
# gate runs (its simulation and its tests) is scanned.
SPIKE_HOST = {
    "spikes/slice/slice_server/server.py",
    "spikes/slice/slice_server/__main__.py",
    "spikes/slice/slice_server/voice.py",
    "spikes/slice2/slice2_server/server.py",  # slice 2's copy of the same host side
    "spikes/slice2/slice2_server/__main__.py",
    "spikes/slice2/slice2_server/voice.py",
    "spikes/specgen1b/serve.py",  # stage 1b's host side: each model call's wall time (M9's cost) and C2's start date
}
# A spike host whose clock is a parameter is exempt by function, not module (stage 1c plan step 2, O157 (4)): the
# body of each named module-level function is skipped, and every other line of the module is scanned.
SPIKE_HOST_FUNCTIONS = {"spikes/specgen1c/host.py": {"wall_clock"}}
EXEMPT_CLOCKS = {"time.monotonic", "time.perf_counter"}
# The one place each exempt clock may be reached: the runners' entry points, which hand it in (review D-2). A test
# passes a fake clock; spikes/specgen1c/tests/conftest.py makes the real one raise there (review D-1).
SPIKE_HOST_CALLERS = {
    "spikes/specgen1c/replay.py": {"main"},
    "spikes/specgen1c/runset.py": {"main"},  # the R&D runner hands the real clock to its calls (plan step 5)
    # the guard's own proof: it calls the clock to show the conftest makes it raise
    "spikes/specgen1c/tests/test_specgen1c_harness.py": {"test_no_test_reaches_the_real_clock"},
}
MUST_SCAN_SPIKES = {
    "spikes/slice/slice_server/sim.py", "spikes/slice/tests/test_voice.py", "spikes/slice2/slice2_server/sim.py",
    "spikes/slice2/tests/test_slice2_voice.py", *SPIKE_HOST_FUNCTIONS, *SPIKE_HOST_CALLERS,
}  # fmt: skip


def scanned_files() -> list[Path]:
    files = [p for p in SRC.rglob("*.py") if _simulated(p)]
    spikes = [
        p
        for root in spike_roots()
        for p in (ROOT / root).rglob("*.py")
        if p.relative_to(ROOT).as_posix() not in SPIKE_HOST
    ]
    tests = sorted((ROOT / "tests").rglob("*.py")) + [ROOT / f for f in root_test_files()]
    return sorted(files) + tests + sorted(spikes)


def _core_imports(node: ast.AST) -> list[str]:
    """What an import statement brings in, as dotted names; ``from numpy import load`` gives ``numpy.load``."""
    if isinstance(node, ast.Import):
        return [a.name for a in node.names]
    if isinstance(node, ast.ImportFrom) and node.level == 0:
        return [node.module or "", *(f"{node.module}.{a.name}" for a in node.names)]
    return []


def _core_file_io(node: ast.AST) -> str | None:
    """A banned builtin named anywhere, numpy's file IO (``np.load``, ``arr.tofile``) or ``scipy.io``."""
    if isinstance(node, ast.Name) and node.id in CORE_BANNED_BUILTINS:
        return f"names builtin {node.id}"
    if isinstance(node, ast.Attribute):
        dotted = _dotted(node) or ""
        parts = dotted.split(".")
        if node.attr == "tofile" or (parts[0] in NUMPY_NAMES and parts[-1] in NUMPY_FILE_IO):
            return f"uses {dotted or node.attr}: file IO"
        if parts[:2] == ["scipy", "io"]:
            return f"uses {dotted}: file IO"
        if parts[0] == "builtins":  # builtins.open, reached without an import through a module that holds it
            return f"uses {dotted}"
    return None


def core_findings(path: Path, source: str) -> list[str]:
    """The sealed core's own scan: no import from SEALED_CORE_BANNED, no banned builtin and no array file IO."""
    out = []
    for node in ast.walk(ast.parse(source)):
        line = getattr(node, "lineno", 0)
        for m in _core_imports(node):
            parts = m.split(".")
            if parts[0] in SEALED_CORE_BANNED or parts[:2] == ["scipy", "io"]:
                out.append(f"{path}:{line}: the core imports {m}")
            elif parts[0] == "numpy" and parts[-1] in NUMPY_FILE_IO:
                out.append(f"{path}:{line}: the core imports {m}: file IO")
        if (hit := _core_file_io(node)) is not None:
            out.append(f"{path}:{line}: the core {hit}")
    return out


# The agent step path, a second sealed set under the core's scan (boundaries §3, DR-S10; npcs_and_sem.md §1), less its
# one host-only module, the injected wall clock.
STEP_PATH = "simcore/adapters/agents"
STEP_PATH_HOST_ONLY = {"simcore/adapters/agents/clock.py"}


def step_path_files() -> list[Path]:
    return sorted(
        p for p in (SRC / STEP_PATH).rglob("*.py") if p.relative_to(SRC).as_posix() not in STEP_PATH_HOST_ONLY
    )


def test_the_agent_step_path_is_scanned_as_the_core_is_but_its_clock():
    scanned = {p.relative_to(SRC).as_posix() for p in step_path_files()}
    assert "simcore/adapters/agents/streams.py" in scanned
    assert not scanned & STEP_PATH_HOST_ONLY
    assert STEP_PATH_HOST_ONLY <= NOT_SIMULATION


@pytest.mark.parametrize(
    "source",
    ["import time\nt = time.monotonic()", "from time import monotonic", "import os\nos.urandom(8)", "f = open('x')"],
)
def test_a_planted_clock_or_os_call_in_the_step_path_is_refused(source):
    assert core_findings(Path("src/simcore/adapters/agents/streams.py"), source)


@pytest.mark.parametrize("source", ["g = np.random.Philox(1)", "from numpy.random import Philox", "b = Philox(1)"])
def test_philox_named_outside_the_per_npc_streams_is_refused(source):
    assert findings(Path("src/simcore/core/world.py"), source)
    assert not _philox_findings(Path("src/simcore/adapters/agents/streams.py"), ast.parse(source))


def test_an_unseeded_philox_in_the_per_npc_streams_is_refused():
    # round 1 DR-S1: an unseeded Philox draws OS entropy, so a rerun's NPC draws would differ
    assert findings(Path("src/simcore/adapters/agents/streams.py"), "g = np.random.Philox()")


def test_the_simulation_and_tests_have_no_hidden_sources_of_nondeterminism():
    scanned = scanned_files()
    assert {p.relative_to(SRC).as_posix() for p in scanned if p.is_relative_to(SRC)} >= MUST_SCAN
    assert {p.relative_to(ROOT).as_posix() for p in scanned} >= MUST_SCAN_SPIKES
    hits = scan_hits({p: p.read_text() for p in scanned})
    core = sorted((SRC / CORE).rglob("*.py"))
    assert {p.relative_to(SRC).as_posix() for p in core} >= MUST_SCAN
    hits += [f for p in [*core, *step_path_files()] for f in core_findings(p.relative_to(ROOT), p.read_text())]
    assert not hits, "\n".join(hits)


@pytest.mark.parametrize(
    "source",
    [
        "import os",
        "from pathlib import Path",
        "import logging.handlers",
        "import tempfile",
        "import maxim.embodiment",
        "from _thread import start_new_thread",
        "f = open('x')",
        "m = __import__('os')",
        "exec('x = 1')",
        "y = eval('1')",
        "s = input()",
        "import builtins",
        "import codecs",
        "import zipfile, gzip",
        "f = open",
        "f = __builtins__['open']",
        "e = getattr(builtins, 'exec')",
        "builtins.open('x')",
        "a = np.load('z.npy')",
        "np.save('z', a)",
        "a = numpy.fromfile('w')",
        "a = np.memmap('m')",
        "a = np.loadtxt('t')",
        "np.savetxt('t', a)",
        "a = np.genfromtxt('t')",
        "np.savez('z', a=a)",
        "arr.tofile('w')",
        "from numpy import load",
        "from scipy import io",
        "import scipy.io",
        "m = scipy.io.loadmat('m')",
    ],
)
def test_the_core_scan_catches(source):
    assert core_findings(Path("x.py"), source + "\n"), source


@pytest.mark.parametrize(
    "source",
    [
        "import math",
        "from . import heat",
        "from simcore.core.grid import MaterialGrid",
        "x = grid.open(1)",
        "# open('x')",
        "a = np.take(k, idx)",
        "from scipy.special import ndtr",
        "from numpy import typing",
        "x = self.load",
    ],
)
def test_the_core_scan_ignores(source):
    assert core_findings(Path("x.py"), source + "\n") == [], source


@pytest.mark.parametrize(
    "source",
    [
        "import random",
        "from random import choice",
        "import secrets",
        "import time as t",
        "from time import time",
        "from datetime import datetime as dt",
        "import timeit",
        "import uuid",
        "from numpy.random import rand",
        "from numpy import random",
        "import numpy.random",
        "x = np.random.rand(3)",
        "x = numpy.random.normal()",
        "x = (np.random\n.rand())",
        "x = np . random . rand()",
        "rng = np.random.default_rng()",
        "rng = np.random.Generator(np.random.PCG64())",
        "t = time.time()",
        "clock = time.time",
        "t = time.perf_counter_ns()",
        "time.sleep(0.1)",
        "d = datetime.now()",
        "d = date.today()",
        "k = hash(name)",
        "k = hash (name)",
        'msg = f"{hash(name)}"',
        "b = os.urandom(8)",
        "r = random_module.SystemRandom()",
    ],
)
def test_the_scan_catches(source):
    assert findings(Path("x.py"), source + "\n"), source


@pytest.mark.parametrize(
    "source",
    [
        "rng = np.random.default_rng(seed)",
        "rng = np.random.default_rng(seed=1)",
        "rng = np.random.Generator(np.random.PCG64(1234))",
        "# never call hash(x) or time.time() here",
        "msg = 'hash(x) and time.time() are banned'",
        'doc = f"{name}: uses np.random.rand"',
        "h = stable_hash(name)",
        "h = hashlib.sha256()",
        "t = world.time_s",
        "self.hash = value.hash(1)",
    ],
)
def test_the_scan_ignores(source):
    assert findings(Path("x.py"), source + "\n") == [], source


def test_a_chain_is_one_finding():
    assert len(findings(Path("x.py"), "x = np.random.rand(3)\n")) == 1


HOST = Path("spikes/specgen1c/host.py")
EXEMPT_BODY = "def wall_clock():\n    import time\n    return time.monotonic()\n"


def test_a_function_exemption_skips_only_that_functions_body():
    assert findings(HOST, EXEMPT_BODY) == []
    elsewhere = EXEMPT_BODY + "def call():\n    return time.monotonic()\n"
    assert [f.split(": ", 1)[1] for f in findings(HOST, elsewhere)] == ["uses time.monotonic: the wall clock"]
    assert findings(HOST, "import time\n" + EXEMPT_BODY), "a module-level import is outside the function"
    assert findings(Path("spikes/other.py"), EXEMPT_BODY), "the exemption names one module's function"


def test_a_function_exemption_must_name_a_function_the_module_has():
    with pytest.raises(AssertionError, match="wall_clock"):
        findings(HOST, "def clock():\n    return 0.0\n")
    with pytest.raises(AssertionError, match="main"):
        findings(Path("spikes/specgen1c/replay.py"), "def run():\n    return 0\n")


@pytest.mark.parametrize(
    ("path", "source"),
    [
        (HOST, EXEMPT_BODY + "def call(clock=None):\n    return wall_clock()\n"),  # review D-2's escape
        (HOST, EXEMPT_BODY + "CLOCK = wall_clock\n"),
        (Path("spikes/specgen1c/calls.py"), "from specgen1c.host import wall_clock\n"),
        (Path("spikes/specgen1c/calls.py"), "def f():\n    return host.wall_clock()\n"),
        (Path("spikes/specgen1c/calls.py"), "from specgen1c.host import *\n"),
        (Path("spikes/specgen1c/calls.py"), "from specgen1c.runner import wall_clock\n"),  # a re-export
        (Path("spikes/specgen1c/calls.py"), "from .host import *\n"),  # delta 3, D3-4
        (Path("spikes/specgen1c/tests/test_x.py"), "from ..host import *\n"),
        (Path("spikes/specgen1c/replay.py"), "def main():\n    pass\ndef other():\n    return host.wall_clock\n"),
    ],
)
def test_the_exempt_clock_is_reached_only_where_the_scan_allows(path, source):
    assert any("outside SPIKE_HOST_CALLERS" in f for f in findings(path, source)), source


@pytest.mark.parametrize(
    "body",
    [
        "    global T\n    import time\n    T = time.monotonic\n    return T()\n",
        "    import time\n    return time.monotonic\n",
        "    import random\n    return random.random()\n",
        "    import time\n    return time.time()\n",
    ],
)
def test_the_exempt_clock_only_reads_a_monotonic_clock(body):
    assert any("does more than read" in f for f in findings(HOST, "def wall_clock():\n" + body)), body


def test_a_star_import_of_another_module_is_not_a_reach_of_the_clock():
    assert findings(Path("spikes/specgen1c/calls.py"), "from specgen1c.records import *\n") == []
    assert findings(Path("spikes/specgen1c/calls.py"), "from .records import *\n") == []
    assert findings(Path("spikes/specgen1c/calls.py"), "from . import *\n") == []
    assert findings(Path("spikes/specgen1c/tests/test_x.py"), "from ....host import *\n") == []  # above the root


def test_the_named_caller_may_hand_the_clock_in():
    source = "def main(clock=None):\n    return clock or host.wall_clock\n"
    assert findings(Path("spikes/specgen1c/replay.py"), source) == []


# The digest scene has boxes only. A cylinder's mask squares its radius as radius_m**2, as fa27d5f did; r*r is not
# the same number for every radius, and at this one, on this grid, the two put a different number of cells inside
# (20 against 24 on the machine that recorded it; delta 2, Executor N-d). No golden digest is committed (see
# the fixed-step note above: only the outcome class is promised across machines), so the test pins the formula: the mask
# is the squaring Python gives radius**2. Where pow rounds exactly, the two agree and the test can't tell them apart.
KNIFE_EDGE_RADIUS_M = 0.28284271247461895


def test_a_cylinder_mask_squares_its_radius_as_fa27d5f_did():
    from simcore.core.grid import MaterialGrid  # noqa: PLC0415

    g = MaterialGrid.empty((3.0, 3.0, 2.0), MATERIALS, dx_m=0.2)
    x, y, z = g.mesh()
    r = KNIFE_EDGE_RADIUS_M
    mask = Cylinder((1.5, 1.5), r, (0.0, 0.8), "wood").mask(g)
    expected = (((x - 1.5) ** 2 + (y - 1.5) ** 2) < r**2) & (z >= 0.0) & (z < 0.8)
    assert np.array_equal(mask, expected)
    # The outcome too (delta 3, Executor N-f): fa27d5f's 20 cells where pow rounds r**2 as this macOS libm does,
    # and the 24 that fa27d5f's own code gives where pow is exact (then r**2 == r*r and the formula is not visible).
    assert int(mask.sum()) == (20 if r**2 != r * r else 24)


CYLINDER_SCENE = Scene(
    (3.0, 3.0, 2.0),
    (Cylinder((1.5, 1.5), 0.37, (0.0, 0.8), "wood", "barrel"), Box((0, 0, 0), (0.6, 3.0, 2.0), "concrete", "wall")),
)


def _cylinder_run(dx_m: float) -> Simulation:
    sim = make(CYLINDER_SCENE, MATERIALS, dx_m=dx_m, limits=LIMITS)
    assert sim.step([record(IGNITE, "barrel", tick=1)]).outcomes[0].success
    physics_steps(sim, 60)  # 30 s, the five 6 s turns this ran before PR 4a
    return sim


@fast_spacings
def test_a_cylinder_scene_is_repeatable_in_process(dx_m):
    assert digest(_cylinder_run(dx_m)) == digest(_cylinder_run(dx_m))


@pytest.mark.parametrize(
    "source",
    [
        "import asyncio\nasyncio.sleep(1)",
        "import asyncio as aio\naio.get_running_loop()",
        "from asyncio import timeout",
        "from asyncio.tasks import gather",
        "import asyncio.tasks",
        "import asyncio\ngetattr(asyncio, 'sleep')",
        "import asyncio\nasyncio.Timeout(None)",
        "def f(connection):\n    return connection.loop.time()",
        "def f(server):\n    return server.get_loop().time()",
        "def f(loop):\n    loop.call_later(1, print)",
        "def f(loop):\n    return loop.time()",
        "def f(connection):\n    return connection.latency",
    ],
)
def test_the_src_scan_sees_asyncio_s_clock(source):
    assert src_findings(Path("src/simcore/host/pacing.py"), source)  # the main test's own entry point for src/


def test_only_the_one_handshake_deadline_may_use_the_loop_s_clock():
    one = "import asyncio\nasyncio.wait_for(x, 1)"
    assert not async_clock_findings(Path("src/simcore/host/server.py"), one)
    assert async_clock_findings(Path("src/simcore/host/server.py"), one + "\nasyncio.wait_for(y, 2)")
    assert async_clock_findings(Path("src/simcore/host/server.py"), "import asyncio\nasyncio.sleep(1)")


def test_the_main_scan_holds_src_to_the_asyncio_half():
    planted = "import asyncio\nasyncio.sleep(1)\n"
    assert scan_hits({SRC / "simcore" / "host" / "pacing.py": planted})  # what the main test runs, on a plant
    assert not scan_hits({ROOT / "tests" / "test_x.py": planted})  # tests may bound a wait
