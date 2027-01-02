"""Untrusted input by source, fail closed (boundaries §5.2, B-4; step 3b delta rounds 4 to 6).

Five allowlists, each a set of names with a reason, so a new input route is refused until someone names it:

- **External imports per layer** (``ALLOWED``), read from grimp's graph, the graph import-linter checks.
- **Every external name per layer** (``EXTERNAL_NAMES``): grimp records ``numpy.lib.npyio`` as ``numpy``, and an
  allowed module carries others with it (``reprlib.builtins``, ``dataclasses.sys``), so this names exactly which
  dotted names each layer reaches. Methods on values are a stated blind spot.
- **What one internal module may take from another:** a name it defines or lists in ``__all__``, never one it only
  imported (``internal_reexports``); and from a gate (``GATES``), only its ``__all__``.
- **The attributes a path-holding module may use** (``PATH_HOLDERS``): path arithmetic, so the modules that hold a
  path open nothing; the file gate does.

Every route counts: ``from m import n``, an attribute chain through any import of ``m``, and ``getattr(m, 'n')``
with a literal name.
"""

from __future__ import annotations

import ast
import importlib
import json
import os
import subprocess
import sys
import types
from pathlib import Path

PACKAGES = ("simcore", "maxim_overdrive")

# Each layer's allowed external modules, with the reason. The most specific key holds for a module.
_NUMERIC = {
    "__future__": "postponed annotations",
    "collections": "Mapping, Sequence and friends from collections.abc",
    "contextlib": "the write window's context manager",
    "dataclasses": "frozen value types",
    "enum": "StrEnum, the closed vocabularies: refusal codes and law cadences",
    "unicodedata": "NFC and NFKC forms, categories and digit values for names and guest text (core.text); pure, no IO",
    "idna": "IDNA2008's code-point tables and contextual rules for a name's characters (schema.Text); pure, no IO",
    "hashlib": "sha256 for versioned content digests (simcore.core.digest) and the per-tick digest; not hash()",
    "struct": "u64 and f64 little-endian bytes, the per-tick digest's byte form (simcore.core.tick_digest, §9)",
    "functools": "cached_property, a region's cells found once from region_id; partial, a member's deferred hash",
    "re": "the shape of a stored digest",
    "itertools": "chain, construction's requests made one at a time so no two full-grid masks are held at once",
    "heapq": "A*'s open set, a binary heap over whole-number keys (simcore.core.walk); pure, no IO",
    "math": "scalar maths",
    "numbers": "Real and Integral, to refuse bools and strings posing as numbers",
    "reprlib": "the bounded echo",
    "types": "MappingProxyType, read-only mappings",
    "typing": "types only",
    "numpy": "the cells; its IO is refused by name in scripts/lint_inputs.py",
    "scipy": "special.ndtr and ndimage.label in the laws; scipy.io is refused by name in scripts/lint_inputs.py",
}
ALLOWED: dict[str, dict[str, str]] = {
    "simcore": {},
    "simcore.core": _NUMERIC,
    "simcore.adapters": {},
    "simcore.adapters.loaders": {
        "__future__": "postponed annotations",
        "collections": "Counter, to find a repeated key; Mapping and Sequence",
        "typing": "types only",
        "pathlib": "the file gate: it reads files from an explicit path",
        "yaml": "the file gate: strict YAML through a SafeLoader subclass",
        "re": "the bare-name check a DataPath joins with",
        "os": "the file gate opens a file once, non-blocking, and stats the descriptor (os.open, os.fstat)",
        "stat": "S_ISREG on the open descriptor: a data file is a regular file",
        "weakref": "WeakKeyDictionary: a DataPath's real path, held by the gate and never by the handle",
    },
    "simcore.adapters.sem": {
        "__future__": "postponed annotations",
        "collections": "Mapping",
        "dataclasses": "the mirror of Maxim's frozen types",
        "typing": "types only",
        "maxim": "the SEM membrane, one of the two engine modules that import maxim (boundaries §8.1)",
    },
    # agents part 2: data/agents/'s gate, which reads every file through loaders.read_yaml (ST-S5)
    "simcore.adapters.agent_files": {"__future__": "postponed annotations"},
    # the agent step path, a second sealed set (boundaries §3): numbers and digests only
    "simcore.adapters.agents": {
        "__future__": "postponed annotations",
        "hashlib": "sha256: an NPC key's spawn-key word, never hash() (npcs_and_sem.md §3.4)",
        "numpy": "Philox, SeedSequence and Generator: Overdrive's per-NPC streams",
    },
    # ...less its one host-only module: the injected wall clock (npcs_and_sem.md §1)
    "simcore.adapters.agents.clock": {
        "__future__": "postponed annotations",
        "collections": "Callable, a type only",
        "dataclasses": "the clock's frozen type",
        "time": "monotonic: the host's one wall clock for the agent line, handed in, never read by the step path",
        "typing": "HostClock, a Protocol",
    },
    "simcore.protocol": {
        "__future__": "postponed annotations",
        "collections": "Mapping and Sequence",
        "dataclasses": "the rig profile's and the wire's frozen types",
        "math": "a grid's cell count (prod)",
        "numpy": "display quantization of a frame's arrays; a frame's arrays as bytes and back",
        "types": "MappingProxyType, read-only mappings",
        "typing": "types only",
    },
    # the wire's one JSON parser (boundaries §9.1): no other protocol module may import json
    "simcore.protocol.strict_json": {
        "__future__": "postponed annotations",
        "collections": "Sequence",
        "json": "the strict decoder's parser, with every hook set, and the encoder",
        "math": "isfinite, to refuse 1e400",
    },
    # the host (boundaries §2.2, layer 8): sessions and their time authority, the intent log and replay, pure values
    "simcore.host": {
        "__future__": "postponed annotations",
        "collections": "Callable, Iterable, Iterator, Mapping and Sequence, types only",
        "dataclasses": "the session's and the log's frozen types",
        "functools": "partial, a log line's reader bound to its line",
        "hashlib": "sha256 for the log's lane chains (sim_core §14, the log's own section); not hash()",
        "types": "MappingProxyType, the log header's empty SEM slots, read-only",
        "typing": "TimeAuthority, a Protocol",
    },
    # the NPC worker's spawn (agent_channel.md §2, §3): a fresh interpreter over a socketpair, its stderr drained
    "simcore.host.agent_channel": {
        "__future__": "postponed annotations",
        "collections": "Mapping, a type only",
        "dataclasses": "the spawned worker's frozen handle",
        "enum": "WorkerRefusal, the worker's exit statuses",
        "os": "os.name: the host refuses to spawn off POSIX; killpg: a worker's process group, killed at close",
        "pathlib": "the agent home, its variables' directories made",
        "socket": "the channel's socketpair",
        "subprocess": "Popen of a fresh interpreter, -s -P, never multiprocessing (it unpickles)",
        "signal": "SIGKILL, sent to a worker's process group",
        "sys": "the running interpreter, sys.executable",
        "threading": "the stderr ring's drain thread and its lock",
    },
    # the NPC worker's entry (agent_channel.md §1-§3): its seals, then Maxim's offline latch; the one agent module
    # that imports maxim (boundaries §8.1)
    "simcore.host.agent_worker": {
        "__future__": "postponed annotations",
        "collections": "Callable, Mapping and Sequence, types only",
        "dataclasses": "the worker's argv and surroundings, frozen",
        "errno": "EBADF: a closed descriptor",
        "maxim": "_offline: the latch it engages before its first frame",
        "os": "its environment, ~, /dev/null, and its open descriptors listed and fstat'd",
        "pathlib": "its cwd, the agent home, and the paths its home variables name",
        "resource": "its hard limits",
        "signal": "SIGXFSZ ignored, so a write past the file-size limit fails rather than kills it",
        "socket": "adopting its end of the channel",
        "stat": "whether stdin and stdout are /dev/null and stderr a pipe",
        "sys": "argv, flags, platform, stderr and its exit status",
    },
    # the recording environment (boundaries §6.3): what a log says it ran on, reported on replay, never refused
    "simcore.host.environment": {
        "__future__": "postponed annotations",
        "collections": "Mapping",
        "numpy": "its version, its build's BLAS (show_config) and the CPU features its dispatch uses (opt_func_info)",
        "platform": "the machine, the Python version, and the OS with its C library's or macOS's release",
        "scipy": "its version",
        "unicodedata": "the Unicode tables' version, which NFC and identity keys rest on (O272)",
    },
    # the WebSocket server (boundaries §5.3): the transport, the only module that speaks to a socket
    "simcore.host.server": {
        "__future__": "postponed annotations",
        "asyncio": "the hello deadline (wait_for)",
        "collections": "Callable and Mapping, the dispatch type",
        "dataclasses": "the host's frozen config",
        "http": "the 403 and 400 statuses of a refused handshake",
        "logging": "the transport's logger, held off DEBUG, where websockets logs each frame's text (a token too)",
        "websockets": "the transport: the server, its handshake hook, close codes and caps",
    },
    # the per-launch tokens (boundaries §5.3): OS entropy that admits sessions and never reaches the world
    "simcore.host.tokens": {
        "__future__": "postponed annotations",
        "dataclasses": "the tokens' frozen type",
        "enum": "Role, a StrEnum",
        "hmac": "compare_digest, a comparison whose time says nothing about the token",
        "os": "an O_EXCL 0600 token file, written, never read",
        "pathlib": "the token file's path",
        "secrets": "fresh tokens each launch",
    },
    "simcore.verify": {
        "__future__": "postponed annotations",
        "collections": "Callable, Hashable and Sequence from collections.abc",
        "dataclasses": "the harness's frozen result types",
        "itertools": "pairwise, to check control values ascend",
        "math": "logarithms and finiteness for observed orders",
    },
    "maxim_overdrive": {},
    "maxim_overdrive.data": {
        "__future__": "postponed annotations",
        "re": "the rig-name check",
        "pathlib": "path arithmetic only (PATH_HOLDERS); the file gate opens the files",
    },
}

# Every external name each layer may reach, by its full dotted name (delta rounds 5 and 6, D5-S1, D6-S1). grimp
# records a module only at its top level, and an allowed module carries others with it (reprlib.builtins,
# contextlib.os, dataclasses.sys, numpy.lib.npyio), so the import list alone can't say what a layer reaches; this can.
# Counted from `from x import y` and from pure attribute chains, through aliases. A method on a value (an array, a
# path) is a stated blind spot. Anything not named here is refused; a test holds each set to exactly today's use.
# the core's types, scalar maths and arrays, two scipy laws, and the Hess solve's SVD (fuel_closure)
_NAMES_CORE = frozenset({
    "__future__.annotations", "collections.Counter", "collections.abc.Callable", "collections.abc.Collection",
    "collections.abc.Iterable",
    "collections.abc.Iterator", "collections.abc.Mapping", "collections.abc.Sequence", "contextlib.contextmanager",
    "dataclasses.asdict", "dataclasses.dataclass", "dataclasses.field", "dataclasses.replace",
    "enum.StrEnum", "functools.cached_property",
    "functools.partial", "hashlib.sha256", "math.ceil", "math.exp", "math.fsum", "math.nextafter",
    "math.inf", "math.isfinite", "math.log", "math.nan", "math.pi", "math.prod", "math.sqrt", "numbers.Integral",
    "numbers.Real", "numpy.arange", "numpy.argmin", "numpy.argwhere", "numpy.asarray",
    "numpy.ascontiguousarray", "numpy.ndarray", "struct.pack", "struct.unpack",
    "numpy.bincount", "numpy.bool_", "numpy.diff", "numpy.errstate", "numpy.float32", "numpy.float64", "numpy.isfinite",
    "numpy.floating", "numpy.floor", "numpy.frombuffer", "numpy.full", "numpy.generic", "numpy.inf", "numpy.integer",
    "numpy.intersect1d", "numpy.max", "numpy.mean", "numpy.take", "numpy.typing.NDArray",
    "numpy.abs", "numpy.array", "numpy.linalg.LinAlgError", "numpy.linalg.norm", "numpy.linalg.svd", "numpy.sum",
    "numpy.uint8", "numpy.where", "numpy.zeros", "re.compile", "reprlib.Repr", "scipy.ndimage", "scipy.ndimage.label",
    "scipy.special.ndtr", "types.MappingProxyType", "typing.Any", "typing.ClassVar", "typing.Literal",
    "typing.NoReturn", "typing.Protocol", "idna.IDNAError", "idna.check_label",
    "typing.cast", "typing.final",  # 6.0b PR (4a): the fuel store's open draft, and the store closed to subclasses
    "unicodedata.category", "unicodedata.digit", "unicodedata.normalize",
    "heapq.heappop", "heapq.heappush", "math.isqrt", "numpy.cumsum", "numpy.dtype", "numpy.int32",  # 5b: walking
    "numpy.clip", "numpy.int64", "numpy.maximum", "numpy.meshgrid", "numpy.minimum",  # 5b: the vectorised walk grid
    "numpy.concatenate", "numpy.nonzero", "numpy.zeros_like",  # 5b PR (3a): footfalls batched per leg (Perf SF-1)
    "numpy.ones", "numpy.all", "numpy.rint", "contextlib.AbstractContextManager",  # 5b: legs, needs, wire rows
    "numpy.repeat", "numpy.stack", "numpy.tile",  # 6.0b: a fuel object's segment and node rows, built whole
    "numpy.flatnonzero", "itertools.chain",  # 6.0b: the overlap broad phase's candidates; lazy construction
    "numpy.spacing",  # 5b PR (3b): the tissue law's steady solve stops within a few ulps of its root
    "numpy.empty",  # 5b PR (3b): digest member 8's empty <f8 array (AD-1)
})  # fmt: skip

# the file gate: paths, and strict YAML through a SafeLoader subclass
_NAMES_LOADERS = frozenset({
    "__future__.annotations", "collections.Counter", "collections.abc.Sequence",
    "os.O_NOCTTY", "os.O_NONBLOCK",
    "os.scandir", "os.stat",
    "os.O_RDONLY", "os.close", "os.fdopen", "os.fstat", "os.open", "pathlib.Path", "re.compile", "stat.S_ISREG",
    "weakref.WeakKeyDictionary", "typing.Any", "yaml.MappingNode", "yaml.SafeLoader", "yaml.YAMLError", "yaml.load",
    "yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG",
})  # fmt: skip

# the membrane: Maxim's frozen SEM types, and their mirror; the Port it writes through is a typing.Protocol (PR 4a)
_NAMES_SEM = frozenset({
    "__future__.annotations", "collections.abc.Mapping", "dataclasses.dataclass", "dataclasses.field",
    "maxim.embodiment.sem.AffordanceSchema", "maxim.embodiment.sem.Entity", "maxim.embodiment.sem.ModulatorResult",
    "maxim.embodiment.sem.SensorReading", "typing.Any", "typing.Protocol", "typing.TYPE_CHECKING",
})  # fmt: skip

# display quantization and the rig profile's type
_NAMES_PROTOCOL = frozenset({
    "__future__.annotations", "collections.abc.Callable", "collections.abc.Mapping", "collections.abc.Sequence",
    "dataclasses.dataclass", "math.prod", "numpy.ascontiguousarray", "numpy.clip", "numpy.dtype", "numpy.float16",
    "numpy.frombuffer", "numpy.generic", "numpy.round", "numpy.typing.NDArray", "numpy.uint8",
    "types.MappingProxyType", "typing.Any",
})  # fmt: skip

# the wire's strict JSON: its parser with every hook set, and finiteness
_NAMES_STRICT_JSON = frozenset({
    "__future__.annotations", "collections.abc.Sequence", "json.JSONDecodeError", "json.dumps", "json.loads",
    "math.isfinite",
})  # fmt: skip

# the harness: frozen results, observed orders by logarithm
_NAMES_VERIFY = frozenset({
    "__future__.annotations", "collections.abc.Callable", "collections.abc.Hashable", "collections.abc.Sequence",
    "dataclasses.dataclass", "itertools.pairwise", "math.inf", "math.isfinite", "math.log", "math.nan",
})  # fmt: skip

# the host's sessions: frozen values and a Protocol
_NAMES_HOST = frozenset({
    "__future__.annotations", "collections.abc.Callable", "collections.abc.Iterable", "collections.abc.Iterator",
    "collections.abc.Mapping", "collections.abc.Sequence", "dataclasses.dataclass", "functools.partial",
    "hashlib.sha256", "types.MappingProxyType", "typing.Protocol",
})  # fmt: skip

# the recording environment: versions, the machine, the BLAS build and the CPU dispatch, and the Unicode data version
_NAMES_HOST_ENVIRONMENT = frozenset({
    "__future__.annotations", "collections.abc.Mapping", "numpy.__version__", "numpy.lib.introspect.opt_func_info",
    "numpy.show_config", "platform.libc_ver", "platform.mac_ver",
    "platform.machine", "platform.python_version", "platform.release", "platform.system", "scipy.__version__",
    "unicodedata.unidata_version",
})  # fmt: skip

# the transport: the server, its handshake hook and close codes, and the hello deadline
_NAMES_HOST_SERVER = frozenset({
    "__future__.annotations", "asyncio.wait_for", "collections.abc.Callable", "collections.abc.Mapping",
    "dataclasses.dataclass", "http.HTTPStatus.BAD_REQUEST", "http.HTTPStatus.FORBIDDEN", "logging.DEBUG",
    "logging.Logger", "logging.LoggerAdapter", "logging.getLogger",
    "websockets.asyncio.server.Server", "websockets.asyncio.server.ServerConnection",
    "websockets.asyncio.server.serve", "websockets.exceptions.ConnectionClosed", "websockets.frames.CloseCode",
    "websockets.frames.CloseCode.POLICY_VIOLATION",
    "websockets.http11.Request", "websockets.http11.Response",
})  # fmt: skip

# the tokens: fresh entropy, a constant-time comparison, an exclusive 0600 file
_NAMES_HOST_TOKENS = frozenset({
    "__future__.annotations", "dataclasses.dataclass", "dataclasses.field", "enum.StrEnum", "hmac.compare_digest",
    "os.O_CREAT", "os.O_EXCL", "os.O_WRONLY", "os.fdopen", "os.open", "pathlib.Path", "secrets.token_urlsafe",
})  # fmt: skip

# agents part 2: the gate, the step path's streams and clock, the worker's spawn and its entry
_NAMES_AGENT_FILES = frozenset({"__future__.annotations"})
_NAMES_AGENTS = frozenset({
    "__future__.annotations", "hashlib.sha256", "numpy.random.Generator", "numpy.random.Philox",
    "numpy.random.SeedSequence",
})  # fmt: skip
_NAMES_AGENTS_CLOCK = frozenset({
    "__future__.annotations", "collections.abc.Callable", "dataclasses.dataclass", "time.monotonic", "typing.Protocol",
})  # fmt: skip
_NAMES_HOST_AGENT_CHANNEL = frozenset({
    "__future__.annotations", "collections.abc.Mapping", "dataclasses.dataclass", "enum.IntEnum", "os.killpg",
    "os.name", "pathlib.Path", "signal.SIGKILL", "socket.socket", "socket.socketpair", "subprocess.DEVNULL",
    "subprocess.PIPE", "subprocess.Popen", "subprocess.TimeoutExpired", "sys.executable", "threading.Lock",
    "threading.Thread",
})  # fmt: skip
_NAMES_HOST_AGENT_WORKER = frozenset({
    "__future__.annotations", "collections.abc.Callable", "collections.abc.Mapping", "collections.abc.Sequence",
    "dataclasses.dataclass", "errno.EBADF", "maxim._offline", "maxim._offline.engage", "maxim._offline.is_offline",
    "os.devnull", "os.environ", "os.fstat", "os.listdir", "os.path.expanduser", "os.stat", "pathlib.Path",
    "pathlib.Path.cwd",
    "resource", "resource.RLIM_INFINITY", "resource.getrlimit", "resource.setrlimit", "signal.SIGXFSZ",
    "signal.SIG_IGN", "signal.signal", "socket.AF_UNIX", "socket.SOCK_STREAM", "socket.socket", "stat.S_ISCHR",
    "stat.S_ISFIFO", "sys.argv", "sys.exit", "sys.flags", "sys.platform", "sys.stderr",
})  # fmt: skip

# path arithmetic and the rig-name check
_NAMES_DATA = frozenset({
    "__future__.annotations", "pathlib.Path", "re.compile",
})  # fmt: skip
EXTERNAL_NAMES: dict[str, frozenset[str]] = {
    "simcore.core": _NAMES_CORE,
    "simcore.adapters.loaders": _NAMES_LOADERS,
    "simcore.adapters.sem": _NAMES_SEM,
    "simcore.adapters.agent_files": _NAMES_AGENT_FILES,
    "simcore.adapters.agents": _NAMES_AGENTS,
    "simcore.adapters.agents.clock": _NAMES_AGENTS_CLOCK,
    "simcore.protocol": _NAMES_PROTOCOL,
    "simcore.protocol.strict_json": _NAMES_STRICT_JSON,
    "simcore.host": _NAMES_HOST,
    "simcore.host.agent_channel": _NAMES_HOST_AGENT_CHANNEL,
    "simcore.host.agent_worker": _NAMES_HOST_AGENT_WORKER,
    "simcore.host.environment": _NAMES_HOST_ENVIRONMENT,
    "simcore.host.server": _NAMES_HOST_SERVER,
    "simcore.host.tokens": _NAMES_HOST_TOKENS,
    "simcore.verify": _NAMES_VERIFY,
    "maxim_overdrive.data": _NAMES_DATA,
}


def external_names(source: str) -> set[str]:
    """The external names a module reaches: imported (``from scipy.special import ndtr``) or used as a pure attribute
    chain (``reprlib.builtins.open``), resolved through its import aliases. Internal (simcore) names are not counted
    here; ``internal_reexports`` holds those."""
    tree = ast.parse(source)
    bound = {"np": "numpy", **_bindings(tree)}  # np is numpy even unimported, as the lint reads it
    inner = {id(n.value) for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
    out = {
        f"{node.module}.{a.name}"
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom) and node.module and node.level == 0 and not _internal(node.module)
        for a in node.names
    }
    for node in ast.walk(tree):
        if id(node) in inner or not isinstance(node, ast.Attribute | ast.Name):
            continue
        if isinstance(node, ast.Name) and not isinstance(node.ctx, ast.Load):
            continue
        dotted = _dotted(node, bound)
        if dotted and not _internal(dotted):
            out.add(dotted)
    return out


def external_name_violations(module: str, source: str) -> list[str]:
    allowed = EXTERNAL_NAMES.get(_layer(module), frozenset())
    return [
        f"{module} reaches {n}, which {_layer(module)}'s name list doesn't name"
        for n in sorted(external_names(source) - allowed)
    ]


# Gate modules: code elsewhere imports from these only the names in their __all__.
GATES = ("simcore.adapters.loaders", "simcore.adapters.agent_files", "maxim_overdrive.data")

# The modules that hold a path for the game, and every attribute each may use (delta rounds 4 and 5): path
# arithmetic, and the few calls each makes on values that aren't paths. Any other method on a path could open it.
# resolve is not here: it reads the filesystem (realpath), so the file gate does it (loaders.existing_directory).
PATH_ARITHMETIC = {"parent", "parents", "name", "stem", "suffix", "with_suffix", "joinpath"}
PATH_HOLDERS: dict[str, dict[str, str]] = {
    "maxim_overdrive.data": {
        "BAD_NAME": "RefusalCode.BAD_NAME, the rig-name refusal's code",
        "compile": "re.compile, the rig-name pattern",
        "fullmatch": "RIG_NAME.fullmatch, the name check",
        "load": "RigProfile.load, which hands the path on",
    },
    "simcore.protocol.tiers": {
        "check": "RIG_PROFILE.schema.check, the constructor's field rules",
        "from_document": "RigProfile.from_document, which builds from a read document",
        "name": "the profile's own name field",
        "read": "RIG_PROFILE.read, the format's reader of the parsed document (no file: read_yaml opened it)",
        "schema": "RIG_PROFILE.schema",
    },
}


_GRAPH = """
import grimp, json, sys
pkgs = sys.argv[1:]
g = grimp.build_graph(*pkgs, include_external_packages=True, cache_dir=None)
internal = {m for m in g.modules if m.split(".")[0] in pkgs}
print(json.dumps({m: sorted(g.find_modules_directly_imported_by(m) - internal) for m in sorted(internal)}))
"""


def external_imports(tree: Path) -> dict[str, list[str]]:
    """Each module of the packages under ``tree/src`` -> the external modules it imports directly, from grimp."""
    env = {**os.environ, "PYTHONPATH": str(tree / "src")}
    run = subprocess.run(
        [sys.executable, "-c", _GRAPH, *PACKAGES], cwd=tree, env=env, capture_output=True, text=True, check=True
    )
    graph: dict[str, list[str]] = json.loads(run.stdout)
    return graph


def _layer(module: str) -> str:
    parts = module.split(".")
    return next(".".join(parts[:i]) for i in range(len(parts), 0, -1) if ".".join(parts[:i]) in ALLOWED)


def allowlist_violations(imports: dict[str, list[str]]) -> list[str]:
    return [
        f"{module} imports {ext}, which {_layer(module)}'s allowlist doesn't name"
        for module, externals in imports.items()
        for ext in externals
        if ext not in ALLOWED[_layer(module)]
    ]


def _gate_all(module: str) -> set[str]:
    return set(importlib.import_module(module).__all__)


def _bindings(tree: ast.Module) -> dict[str, str]:
    """Local name -> the module path it stands for: ``import a.b as c`` gives c -> a.b, ``import a.b`` gives a -> a,
    ``from a import b`` gives b -> a.b."""
    out: dict[str, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            out |= {
                (a.asname or a.name.split(".")[0]): (a.name if a.asname else a.name.split(".")[0]) for a in node.names
            }
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            out |= {(a.asname or a.name): f"{node.module}.{a.name}" for a in node.names}
    return out


def _dotted(node: ast.AST, bound: dict[str, str]) -> str | None:
    parts: list[str] = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name) and node.id in bound:
        return ".".join([bound[node.id], *reversed(parts)])
    return None


def gate_reexports(module: str, source: str) -> list[str]:
    """Names a non-gate module takes from a gate that the gate's ``__all__`` doesn't offer, by any route
    ``internal_reexports`` follows: ``from gate import x``, ``gate.x``, ``getattr(gate, 'x')`` (delta rounds 4, 5)."""
    if module in GATES:
        return []
    tree = ast.parse(source)
    return sorted(
        {
            f"{module} takes {names[0]} from {start}"
            for start, names, _ in _routes(tree, _bindings(tree))
            for gate in GATES
            if start == gate and names[0] not in _gate_all(gate)
        }
    )


def _defined(module: str) -> set[str]:
    """Names a module defines itself (``def``, ``class``, assignment, at its top level or inside a top-level ``if`` or
    ``try``), plus its ``__all__``: what may be imported from it."""
    mod = importlib.import_module(module)
    tree = ast.parse(Path(mod.__file__ or "").read_text())
    out = set(getattr(mod, "__all__", ()))
    stack: list[ast.stmt] = list(tree.body)
    while stack:
        node = stack.pop()
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
            out.add(node.name)
        elif isinstance(node, ast.Assign | ast.AnnAssign | ast.AugAssign):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            out |= {n.id for t in targets for n in ast.walk(t) if isinstance(n, ast.Name)}
        elif isinstance(node, ast.TypeAlias):
            out.add(node.name.id)
        elif isinstance(node, ast.If | ast.Try):
            stack += [
                *node.body,
                *node.orelse,
                *getattr(node, "finalbody", []),
                *(h for x in getattr(node, "handlers", []) for h in x.body),
            ]
    return out


def _internal(name: str) -> bool:
    return name.split(".", maxsplit=1)[0] in PACKAGES


def _hop(module: str, name: str) -> str | None:
    """``module.name``: the submodule it names, or None when ``module`` defines it; KeyError when it is neither."""
    obj = getattr(importlib.import_module(module), name, None)
    if isinstance(obj, types.ModuleType) and obj.__name__ == f"{module}.{name}":  # its own submodule, not numpy
        return f"{module}.{name}"
    if name in _defined(module):
        return None
    raise KeyError(name)


def _routes(tree: ast.Module, bound: dict[str, str]) -> list[tuple[str, list[str], int]]:
    """Every (internal module, names taken from it in turn, line): ``from m import n``, the longest module prefix of an
    attribute chain, and ``getattr(module, 'n')`` with a literal name."""
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module and _internal(node.module) and node.level == 0:
            out += [(node.module, [a.name], node.lineno) for a in node.names]
        elif isinstance(node, ast.Attribute) and (dotted := _dotted(node, bound)):
            parts = dotted.split(".")
            prefix = next((i for i in range(len(parts) - 1, 0, -1) if _is_internal_module(".".join(parts[:i]))), None)
            if prefix is not None:
                out.append((".".join(parts[:prefix]), parts[prefix:], node.lineno))
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "getattr":
            target = _dotted(node.args[0], bound) if node.args else None
            literal = node.args[1].value if len(node.args) > 1 and isinstance(node.args[1], ast.Constant) else None
            if target and _is_internal_module(target) and isinstance(literal, str):
                out.append((target, [literal], node.lineno))
    return out


def internal_reexports(module: str, source: str) -> list[str]:
    """A name taken from an internal module that it neither defines nor lists in ``__all__``: something it imported
    itself, re-exported (delta round 5, D5-S2: ``from simcore.core.grid import np`` gave the membrane numpy)."""
    tree = ast.parse(source)
    out = set()
    for start, names, line in _routes(tree, _bindings(tree)):
        current: str | None = start
        for name in names:
            if current is None:
                break
            try:
                current = _hop(current, name)
            except KeyError:
                out.add(f"{module}:{line}: takes {name} from {current}, which only imports it")
                break
    return sorted(out)


def _is_internal_module(name: str) -> bool:
    return _internal(name) and _is_module(name)


def _is_module(name: str) -> bool:
    try:
        importlib.import_module(name)
    except ImportError:
        return False
    return True


def path_holder_violations(module: str, source: str) -> list[str]:
    """Attributes a path-holding module uses beyond its allowlist, by attribute or by ``getattr`` with a literal
    name: any path method but arithmetic could open the path it holds (delta round 5, Executor N-g)."""
    allowed = PATH_ARITHMETIC | set(PATH_HOLDERS[module])
    tree = ast.parse(source)
    used = {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
    used |= {
        n.args[1].value
        for n in ast.walk(tree)
        if isinstance(n, ast.Call)
        and isinstance(n.func, ast.Name)
        and n.func.id == "getattr"
        and len(n.args) > 1
        and isinstance(n.args[1], ast.Constant)
        and isinstance(n.args[1].value, str)
    }
    return sorted(f"{module} uses .{a}" for a in used - allowed)
