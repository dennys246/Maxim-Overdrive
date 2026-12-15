"""Stage 1c's engine configurations (``engine.yaml``, ``specgen1c-engine`` v1; brief §6, plan step 2).

An entry is what a server must be for a run to name it: its llama.cpp build, its flags (with stage 1's placeholder
for the host), its context and slots, which the flags must say too, and the output cap each call asks for. A run's
pipeline holds the entry's ``sha256/c14n-1:`` digest (``records.pipeline``). ``check_server`` holds a live server's
``/props`` to an entry, as stage 1's ``generate.check_server`` holds it to arms.yaml.
"""

from __future__ import annotations

import functools
import re
from collections.abc import Mapping
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from specgen1b.strict import FileRefused, exact_keys, read_yaml_mapping, version

from simcore.core.digest import digest

ENGINE_YAML = Path(__file__).resolve().parent / "engine.yaml"
FORMAT, VERSION = "specgen1c-engine", 1
NAME = re.compile(r"engine-[1-9][0-9]*")
BUILD = re.compile(r"build ([0-9]+) \(([0-9a-f]+)\)")
ENTRY_KEYS = {"what", "llama_cpp", "server_flags", "n_ctx", "slots", "max_output_tokens"}


class ServerRefused(RuntimeError):
    """The server isn't the configuration the run names: its build, model file, context or slots differ."""


@dataclass(frozen=True)
class Engine:
    name: str
    what: str
    llama_cpp: str
    server_flags: str
    n_ctx: int
    slots: int
    max_output_tokens: int

    def record(self) -> dict[str, Any]:
        return asdict(self)

    def digest(self) -> str:
        """The configuration's digest: every field but ``what``, the prose note, which names nothing a server does
        (review A-6)."""
        return digest({k: v for k, v in self.record().items() if k != "what"})

    @property
    def build_info(self) -> str:
        """The ``/props`` build_info of the build: 'b10621-c1d0e7a00' from 'build 10621 (c1d0e7a00)' (errata E9)."""
        match = BUILD.fullmatch(self.llama_cpp)
        assert match is not None  # read_engines refuses any other spelling
        return f"b{match[1]}-{match[2]}"


def _whole(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def _entry(name: str, raw: object) -> Engine:
    what = f"engine.yaml: {name}"
    if not isinstance(raw, Mapping):
        raise FileRefused(f"{what}: a mapping is required")
    exact_keys(raw, ENTRY_KEYS, what)
    if not all(isinstance(raw[k], str) and raw[k].strip() for k in ("what", "llama_cpp", "server_flags")):
        raise FileRefused(f"{what}: what, llama_cpp and server_flags are text")
    if BUILD.fullmatch(raw["llama_cpp"]) is None:
        raise FileRefused(f"{what}: llama_cpp reads 'build <number> (<commit>)'")
    if not all(_whole(raw[k]) for k in ("n_ctx", "slots", "max_output_tokens")):
        raise FileRefused(f"{what}: n_ctx, slots and max_output_tokens are whole numbers above 0")
    flags = raw["server_flags"].split()
    if not (_flag(flags, "-c") == str(raw["n_ctx"]) and _flag(flags, "--parallel") == str(raw["slots"])):
        raise FileRefused(f"{what}: the flags' -c and --parallel must be n_ctx and slots")
    if raw["max_output_tokens"] >= raw["n_ctx"]:
        raise FileRefused(f"{what}: the output cap must leave room for a prompt in the context")
    return Engine(name, **raw)


def _flag(flags: list[str], name: str) -> str | None:
    """The value after the one ``name`` in ``flags``, or None when it is missing, repeated or last."""
    at = [i for i, f in enumerate(flags) if f == name]
    return flags[at[0] + 1] if len(at) == 1 and at[0] + 1 < len(flags) else None


def read_engines(path: Path) -> dict[str, Engine]:
    raw = read_yaml_mapping(path)
    exact_keys(raw, {"format", "version", "engines"}, path.name)
    if raw["format"] != FORMAT:
        raise FileRefused(f"{path.name}: format {raw['format']!r} isn't {FORMAT!r}")
    version(raw, VERSION, path.name)
    entries = raw["engines"]
    if not isinstance(entries, Mapping) or not entries:
        raise FileRefused(f"{path.name}: engines is a mapping of at least one entry")
    bad = sorted(str(n) for n in entries if not (isinstance(n, str) and NAME.fullmatch(n)))
    if bad:
        raise FileRefused(f"{path.name}: entries are named engine-<n>, not {bad}")
    return {name: _entry(name, entry) for name, entry in entries.items()}


@functools.cache
def load_engines() -> dict[str, Engine]:
    return read_engines(ENGINE_YAML)


def engine(name: str) -> Engine:
    engines = load_engines()
    if name not in engines:
        raise FileRefused(f"engine.yaml has no {name!r}; it has {sorted(engines)}")
    return engines[name]


def check_server(props: object, e: Engine, model_file: str) -> str:
    """The server must be ``e``: its build, the model file, and the context and slots its flags set. Returns its
    build_info. The model path is checked by its name, never recorded: it names a private home directory."""
    if not isinstance(props, Mapping):
        raise ServerRefused(f"the server's /props is {type(props).__name__}, not a mapping")
    build = str(props.get("build_info", ""))
    if build != e.build_info:
        raise ServerRefused(f"the server is build {build!r}; {e.name} is {e.llama_cpp!r}")
    if Path(str(props.get("model_path", ""))).name != model_file:
        raise ServerRefused(f"the server serves another model file than {model_file!r}")
    settings = props.get("default_generation_settings")
    n_ctx = settings.get("n_ctx") if isinstance(settings, Mapping) else None
    if n_ctx != e.n_ctx:
        raise ServerRefused(f"the server's context is {n_ctx!r} tokens; {e.name} sets {e.n_ctx} (-c)")
    if props.get("total_slots") != e.slots:
        raise ServerRefused(f"the server has {props.get('total_slots')!r} slots; {e.name} sets {e.slots} (--parallel)")
    return build
