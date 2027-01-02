"""File gates: the material table, fire's chemistry and recipes, and the action and world limits, read from YAML,
strictly, into the core's types.

The core reads no files (boundaries §3); these loaders are the engine's edge to the file system. Each takes an
explicit path: where a game keeps its data is the game's business (``maxim_overdrive.data``), never the engine's.
"""

from __future__ import annotations

import os
import re
import stat
import weakref
from collections import Counter
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import yaml

from simcore.core.body.need_files import COUPLING_FILE, NEED_FILE, CouplingFile, NeedFile
from simcore.core.body.reservoir import TISSUE, Reservoir
from simcore.core.body.spec import ARCHETYPE, Archetype
from simcore.core.checks import identity_key, shown
from simcore.core.chemistry import CHEMISTRY, Chemistry
from simcore.core.fuel_catalogue import RECIPE, Recipe
from simcore.core.item_types import ITEM_TYPE, ITEM_TYPE_INDEX, MAX_ITEM_TYPES, ItemTypes, type_numbers
from simcore.core.limits import ACTION_LIMITS, ActionLimits
from simcore.core.materials import MATERIAL_TABLE, MaterialTable
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.world_limits import WORLD_LIMITS, WorldLimits

# Each data format is a simcore.core.schema.Format declared beside its type (MATERIAL_TABLE in materials,
# ACTION_LIMITS in limits, RIG_PROFILE in simcore.protocol.tiers, SCENE in scene), so its version, its keys and its
# rules live in one place; a loader here reads the file strictly and hands the document to that Format, the one reader.
# The gate's API. Code outside the gates imports only these names from here, never a module this file imports
# (pathlib, yaml): tests/test_input_allowlist.py holds every import from a gate to its __all__ (delta round 4, D4-S2).
__all__ = [
    "MAX_LOG_BYTES",
    "DataPath",
    "FilePath",
    "existing_directory",
    "load_action_limits",
    "load_archetype",
    "load_chemistry",
    "load_coupling_file",
    "load_item_types",
    "load_materials",
    "load_need_file",
    "load_recipes",
    "load_tissue",
    "load_world_limits",
    "read_log_text",
    "read_need_documents",
    "read_recipe_documents",
    "read_yaml",
    "read_yaml_text",
]


class DataPath:
    """A place in a game's bundled data that only these gates open (B29; step 3b delta round 7, D7-N2).

    The game's data locator hands out one of these, never a ``pathlib.Path``: it joins bare names with ``/`` and
    prints itself, and nothing else, so game code can't read a data file past the strict YAML gate. It holds no path
    at all: the gate keeps each handle's real path in ``_REAL``, which code outside this module can't import (a gate
    exports only its ``__all__``) or read through a namespace (``vars(module)`` is refused by the input lint), so
    there is no ``_path`` to reach past it (delta reviews 2 and 3, N1, R3-3). It has no ``__fspath__``, so ``open``
    and ``Path`` refuse it. Only the gate makes one (a private token), and a copy is the same handle, so none exists
    without its path (R3-6). Handles compare and hash by identity: compare their text, and never iterate a set of
    them, whose order follows memory addresses.
    """

    __slots__ = ("__weakref__",)

    def __init__(self, token: object) -> None:
        if token is not _MADE_BY_THE_GATE:
            raise TypeError("a DataPath is made by the file gate (existing_directory), never directly")

    def __copy__(self) -> DataPath:
        return self

    def __deepcopy__(self, memo: object) -> DataPath:
        return self

    def __truediv__(self, name: object) -> DataPath:
        if not isinstance(name, str) or not _BARE_NAME.fullmatch(name) or name in (".", ".."):
            raise Refused(f"a data path joins bare names only, got {shown(name)}", code=RefusalCode.BAD_NAME)
        return _data_path(_REAL[self] / name)

    def __str__(self) -> str:
        return str(_REAL[self])

    def __repr__(self) -> str:
        return f"DataPath({str(_REAL[self])!r})"


_REAL: weakref.WeakKeyDictionary[DataPath, Path] = weakref.WeakKeyDictionary()
_MADE_BY_THE_GATE = object()


def _data_path(path: Path) -> DataPath:
    handle = DataPath(_MADE_BY_THE_GATE)
    _REAL[handle] = path
    return handle


_BARE_NAME = re.compile(r"[A-Za-z0-9_.-]+")
# A path a caller hands a gate: the only file-reading module is this one, so callers name paths without pathlib.
FilePath = str | Path | DataPath


def _path(path: FilePath) -> Path:
    return _REAL[path] if isinstance(path, DataPath) else Path(path)


class _StrictLoader(yaml.SafeLoader):
    """``yaml.SafeLoader`` that refuses a mapping with a repeated key instead of keeping the last value."""


def _no_duplicate_keys(loader: _StrictLoader, node: yaml.MappingNode) -> dict[Any, Any]:
    # Repeats are judged among the keys written in this mapping; a key that overrides one merged in from <<: is the
    # point of a merge, not a repeat.
    written = [loader.construct_object(k, deep=True) for k, _ in node.value if k.tag != "tag:yaml.org,2002:merge"]
    for key in written:
        if not isinstance(key, (str, int, float, bool)) and key is not None:
            raise Refused(f"a mapping key must be a plain value, got {type(key).__name__}", code=RefusalCode.BAD_SHAPE)
    repeated = sorted({str(k) for k, n in Counter(written).items() if n > 1})
    if repeated:
        raise Refused(f"repeated key(s) {repeated} in a mapping", code=RefusalCode.DUPLICATE_KEY)
    loader.flatten_mapping(node)  # resolve merge keys (<<:) as SafeLoader does; the written keys come last and win
    return dict(loader.construct_pairs(node, deep=True))


_StrictLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _no_duplicate_keys)


def existing_directory(base: str | Path, candidates: Sequence[str], what: str) -> DataPath:
    """The first of ``candidates`` (relative to ``base``, ``..`` allowed) that is a directory, as a ``DataPath``, or a
    FileNotFoundError that names them all.

    ``base`` is resolved before any arithmetic, so data beside a package reached through a symlink is found beside
    the real package (delta round 6, Executor N-h). Only a ``DataPath`` leaves: the game's data locator never holds a
    ``pathlib.Path`` it could open past the strict YAML gate (B29; step 3b(b) delta review, D1)."""
    if any(Path(c).is_absolute() for c in candidates):  # a programming error: candidates are written in code
        raise TypeError(f"{what}: candidates are relative to the package, got {list(candidates)}")
    real = Path(base).resolve()  # realpath reads the filesystem, so it happens here, in the gate
    tried = [(real / c).resolve() for c in candidates]
    for candidate in tried:
        if candidate.is_dir():
            return _data_path(candidate)
    raise FileNotFoundError(f"{what}: none of {', '.join(str(c) for c in tried)} is a directory")


MAX_FILE_BYTES = 16 * 2**20  # a data file's budget, checked before it is read (boundaries §5.4); core.yaml is 2 kB


def _text_of(path: FilePath, budget: int) -> str:
    """The file's text as UTF-8 (never the machine's locale), or a Refused: a data file is a regular file (a FIFO or
    /dev/zero reports 0 bytes and never ends) of at most ``budget`` bytes, read when called so a test's patch holds.

    Opened once, non-blocking, and judged on the open descriptor, so a symlink swapped for a FIFO between a check and
    the open can't hang the read (delta review 2, N4). At most ``MAX_FILE_BYTES + 1`` bytes are read, so a file that
    grows is still bounded. A missing file is the documented FileNotFoundError (delta round 5, D5-N1)."""
    try:
        fd = os.open(_path(path), os.O_RDONLY | os.O_NONBLOCK | os.O_NOCTTY)  # a tty opened to stat it stays inert
    except ValueError:  # an embedded NUL: no file has that name
        raise Refused(f"{shown(str(path))}: not a file name", code=RefusalCode.BAD_NAME) from None
    except FileNotFoundError:
        raise FileNotFoundError(f"{path}: no such file") from None
    except OSError as exc:  # unreadable, a symlink loop: reported, with the file, as the refusal
        raise Refused(f"{path}: can't be read ({exc.strerror})", code=RefusalCode.BAD_SHAPE) from None
    if not stat.S_ISREG(os.fstat(fd).st_mode):  # judged on the descriptor, before anything reads from it
        os.close(fd)
        raise Refused(f"{path}: not a regular file", code=RefusalCode.BAD_SHAPE)
    with os.fdopen(fd, "rb") as handle:
        data = handle.read(budget + 1)
    if len(data) > budget:
        raise Refused(f"{path}: larger than {budget} bytes, past its budget", code=RefusalCode.OVER_BUDGET)
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        raise Refused(f"{path}: not UTF-8 text", code=RefusalCode.BAD_SHAPE) from None


def read_yaml(path: FilePath) -> object:
    """A data file parsed strictly: invalid YAML and repeated keys are refused, with the file named.

    Every data loader reads through here, so none of them can keep the last of two values for one key. The grammar
    is ``read_yaml_text``'s, applied to the file's text."""
    return read_yaml_text(_text_of(path, MAX_FILE_BYTES), str(path))


def read_yaml_text(text: str, what: str) -> object:
    """YAML text parsed by the strict grammar, the text-level entry point (records_layout §4): invalid YAML and
    repeated keys are refused, with ``what`` named.

    For text that is not a whole file of its own, such as a record's front matter, which ``scripts/records.py``
    splits from its body. A scalar SafeLoader can't build (``2026-02-30``, ``!!int x``, ``!!bool maybe``, a
    5,000-digit int) is a refusal too: those raise ValueError, KeyError or AttributeError inside PyYAML's
    constructors (step 3b(b) review, T1-S1, S2). The handler wraps the whole load, so a bug in ``_StrictLoader``'s
    own constructors would read as the text's ``bad_shape`` too: narrowing it needs a hook per scalar constructor,
    which no refusal so far has needed (D-N5). Text past ``MAX_FILE_BYTES`` is refused before it is parsed.
    """
    if type(text) is not str:
        raise Refused(f"{what}: YAML text must be a str, got {type(text).__name__}", code=RefusalCode.BAD_SHAPE)
    if len(text.encode("utf-8", "surrogatepass")) > MAX_FILE_BYTES:
        raise Refused(f"{what}: larger than {MAX_FILE_BYTES} bytes, no data file is", code=RefusalCode.OVER_BUDGET)
    try:
        return yaml.load(text, Loader=_StrictLoader)  # a SafeLoader subclass
    except yaml.YAMLError as exc:  # reported, with the text's name, as the refusal
        raise Refused(f"{what}: not valid YAML: {exc}", code=RefusalCode.BAD_SHAPE) from None
    except RecursionError:  # the parser recurses per level; no data file nests this deep
        raise Refused(f"{what}: nested too deeply to be a data file", code=RefusalCode.OVER_BUDGET) from None
    except Refused as exc:
        raise Refused(f"{what}: {exc}", code=exc.code, field=exc.field) from None
    except (ValueError, KeyError, AttributeError, TypeError, OverflowError) as exc:  # a scalar it can't build
        message = f"{what}: a value YAML can't build ({type(exc).__name__}): {shown(str(exc))}"
        raise Refused(message, code=RefusalCode.BAD_SHAPE) from None


def load_materials(path: FilePath) -> MaterialTable:
    """The material table in the file at ``path``, at its format's version, or a ValueError saying why not."""
    return MaterialTable.from_document(MATERIAL_TABLE.read(read_yaml(path), f"material table {path}"))


def load_action_limits(path: FilePath) -> ActionLimits:
    """The action limits in the file at ``path``, at their format's version, or a ValueError saying why not."""
    return ActionLimits.from_document(ACTION_LIMITS.read(read_yaml(path), f"action limits {path}"))


def load_chemistry(path: FilePath) -> Chemistry:
    """Fire's chemistry in the file at ``path`` (fire_solid §5.1), at its format's version, or a ValueError saying
    why not."""
    return Chemistry.from_document(CHEMISTRY.read(read_yaml(path), f"chemistry {path}"))


def load_world_limits(path: FilePath) -> WorldLimits:
    """The world limits in the file at ``path`` (fire_solid §1.3), at their format's version, or a ValueError saying
    why not."""
    return WorldLimits.from_document(WORLD_LIMITS.read(read_yaml(path), f"world limits {path}"))


MAX_NEED_FILES = 64  # far above the shipped needs; a directory listing more is refused as it is listed


def read_need_documents(directory: FilePath) -> dict[str, object]:
    """Every need file in ``directory``, ``<name>.yaml``, as parsed (``read_yaml``), keyed by need: the core reads
    them by ``NEED_FILE`` and registers each with its module at the world's tick (``simcore.core.inputs.needs``), so
    a missing shipped need's file is an error naming it, never a world without that need, and an extra one is refused
    too (AD-8). Anything else in the directory is refused, so no file is silently skipped: ``couplings/`` (§8.2)
    too, until the first coupling ships with the gate that reads it (checklist, §8.2 couplings)."""
    return {p.stem: read_yaml(p) for p in _yaml_files(_path(directory), "need", most=MAX_NEED_FILES)}


def load_tissue(path: FilePath) -> Reservoir:
    """The tissue reservoir in the file at ``path`` (bodies.md §8.2), at its format's version, or a ValueError saying
    why not."""
    return Reservoir.from_document(TISSUE.read(read_yaml(path), f"tissue reservoir {path}"))


MAX_RECIPES = 2**16  # one per u16 id, counted while the directory is listed (boundaries §5.4)
_DATA_FILE = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.-]*\.yaml")  # a bare name with a stem, never ".yaml"


def load_recipes(directory: FilePath) -> tuple[Recipe, ...]:
    """Every recipe in ``directory``, one per ``.yaml`` file, in sorted file name order (fire_solid §5.1: ids come
    from the files, never from the order a directory lists them), or a ValueError saying why not. Anything else in the
    directory (a subdirectory, a dotfile, another suffix, a broken link) is refused, so no file is silently skipped, and
    the whole set is held to one data file's budget, ``MAX_FILE_BYTES``, before any of it is read."""
    entries = _yaml_files(_path(directory), "recipe", most=MAX_RECIPES)
    return tuple(Recipe.from_document(RECIPE.read(read_yaml(p), f"recipe {p}")) for p in entries)


def read_recipe_documents(directory: FilePath) -> tuple[object, ...]:
    """Every recipe file in ``directory`` as parsed (``read_yaml``), in sorted file name order, under
    ``load_recipes``' directory rules: a world's recipe set (``WorldDocuments.recipes``), which the core reads by
    ``RECIPE`` when it builds the world (``simcore.core.inputs.build``), so the set is read once, in one place."""
    return tuple(read_yaml(p) for p in _yaml_files(_path(directory), "recipe", most=MAX_RECIPES))


MAX_LOG_BYTES = 64 * 2**20  # an intent log's budget in v0 (sim_core §14), checked before it is read


def read_log_text(path: FilePath) -> str:
    """An intent log's text (sim_core.md §14) under ``MAX_LOG_BYTES``: the bytes only, for the host's log reader,
    which holds every line to the format. Refused as a data file is, beyond its own budget."""
    return _text_of(path, MAX_LOG_BYTES)


def _stem(path: Path, what: str) -> str:
    """A named document's name, its file's stem, under the rule a directory's files are held to (``_DATA_FILE``) and
    an identity key (``checks.identity_key``), or a Refused: a name reaches a join line and ``welcome`` (Trust N2)."""
    if not _DATA_FILE.fullmatch(path.name):
        raise Refused(f"{what} {path}: not a .yaml file with a plain name", code=RefusalCode.BAD_NAME)
    return identity_key(path.stem, f"{what} {path}'s name")


def load_archetype(path: FilePath, *, tick_us: int) -> Archetype:
    """The body archetype in the file at ``path`` (``content/bodies/<name>.yaml``, bodies.md §3), named by its
    file, at its format's version, its walking speeds as steps at the world's ``tick_us``, or a ValueError saying why
    not."""
    real = _path(path)
    name = _stem(real, "body archetype")
    return Archetype.from_document(
        ARCHETYPE.read(read_yaml(real), f"body archetype {real}"), name=name, tick_us=tick_us
    )


def load_need_file(path: FilePath) -> NeedFile:
    """A need's parameters in the file at ``path`` (``data/needs/<name>.yaml``, bodies.md §8.2), named by its file,
    or a ValueError saying why not. The need's module checks the names are its own when it registers."""
    real = _path(path)
    name = _stem(real, "need file")
    return NeedFile.from_document(NEED_FILE.read(read_yaml(real), f"need file {real}"), name=name)


def load_coupling_file(path: FilePath) -> CouplingFile:
    """A coupling's parameters in the file at ``path`` (``data/needs/couplings/<name>.yaml``, bodies.md §8.2), named
    by its file, or a ValueError saying why not."""
    real = _path(path)
    name = _stem(real, "coupling file")
    return CouplingFile.from_document(COUPLING_FILE.read(read_yaml(real), f"coupling file {real}"), name=name)


ITEM_TYPE_INDEX_FILE = "type_index.yaml"  # bodies.md §5.1: the item numbers, beside the types they number


def load_item_types(directory: FilePath) -> ItemTypes:
    """Every item type in ``directory`` (``content/items/``, bodies.md §5.1), numbered by its ``type_index.yaml``, or
    a ValueError saying why not (a FileNotFoundError for a missing index). The directory is held to ``load_recipes``'
    rules, and listed and budgeted before any file is read: anything but a ``.yaml`` file is refused, the whole set is
    held to one data file's budget, and the entries to one per type number and the index. Each other file is one
    type, named by its file's stem; a type the index lacks is refused."""
    root = _path(directory)
    listed = _yaml_files(root, "item type", most=MAX_ITEM_TYPES + 1)
    index = root / ITEM_TYPE_INDEX_FILE
    numbers = type_numbers(ITEM_TYPE_INDEX.read(read_yaml(index), f"item type index {index}"))
    files = [p for p in listed if p.name != ITEM_TYPE_INDEX_FILE]
    documents = {_stem(p, "item type"): ITEM_TYPE.read(read_yaml(p), f"item type {p}") for p in files}
    return ItemTypes.build(numbers, documents)


def _yaml_files(directory: Path, what: str, *, most: int) -> list[Path]:
    """The ``.yaml`` files of a directory whose every entry is one ``what`` file, at most ``most`` of them, in
    code-point order, held together to one data file's budget before any is read."""
    names = _listed(directory, most)
    for name in names:
        if not _DATA_FILE.fullmatch(name):
            article = "an" if what[0] in "aeiou" else "a"  # "an item type file" (Wire N2)
            raise Refused(f"{directory}: {shown(name)} is not {article} {what} file", code=RefusalCode.BAD_NAME)
    total = sum(_size(directory / name) for name in names)
    if total > MAX_FILE_BYTES:
        raise Refused(
            f"{directory}: its {what}s hold {total} bytes, past {MAX_FILE_BYTES}", code=RefusalCode.OVER_BUDGET
        )
    return [directory / name for name in names]


def _listed(directory: Path, most: int) -> list[str]:
    """The directory's entry names in code-point order (the same on every machine and locale), counted as they are
    listed, or a coded refusal for a directory that can't be listed."""
    names: list[str] = []
    try:
        with os.scandir(directory) as listing:
            for entry in listing:
                names.append(entry.name)
                if len(names) > most:  # stop listing; refused below, outside the handlers
                    break
    except ValueError:  # an embedded NUL: no directory has that name
        raise Refused(f"{shown(str(directory))}: not a directory name", code=RefusalCode.BAD_NAME) from None
    except FileNotFoundError:
        raise FileNotFoundError(f"{directory}: no such directory") from None
    except OSError as exc:  # not a directory, unreadable: reported, with the directory, as the refusal
        raise Refused(f"{directory}: can't be listed ({exc.strerror})", code=RefusalCode.BAD_SHAPE) from None
    if len(names) > most:
        raise Refused(f"{directory}: more than {most} entries", code=RefusalCode.OVER_BUDGET)
    return sorted(names)


def _size(path: Path) -> int:
    try:
        return os.stat(path).st_size
    except OSError as exc:  # a broken link, a loop, unreadable: refused, with the file named
        raise Refused(f"{path}: can't be read ({exc.strerror})", code=RefusalCode.BAD_SHAPE) from None
