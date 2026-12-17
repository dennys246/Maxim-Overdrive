"""Every Hypothesis test draws fixed examples (O193; CLAUDE.md, "Tests are deterministic and fast"): the profile is
loaded before any test, it empties the local-constants pool, the collection hook refuses a test that draws unfixed
examples, and no test file reaches past the hook (a ``@given`` inside a test body isn't collected, so it is
scanned)."""

from __future__ import annotations

import ast
import importlib.util
import sys
import tomllib
from pathlib import Path
from types import SimpleNamespace

import pytest
from hypothesis import given, seed, settings
from hypothesis import strategies as st
from hypothesis.internal.conjecture import providers
from hypothesis.internal.constants_ast import Constants

from tests import _hypothesis_profile

ROOT = Path(__file__).resolve().parents[1]
PROFILE_MODULE = Path(_hypothesis_profile.__file__).resolve()


def test_every_test_runs_under_the_profile_with_fixed_examples_and_no_local_constants(request):
    assert settings.get_current_profile_name() == _hypothesis_profile.PROFILE
    current = settings()
    assert (current.derandomize, current.database, current.deadline) == (True, None, None)
    assert providers._get_local_constants() == Constants()
    root_conftest = request.config.pluginmanager.get_plugin(str(ROOT / "conftest.py"))
    assert root_conftest.pytest_collection_modifyitems is _hypothesis_profile.refuse_unfixed


def _examples() -> list[str]:
    drawn: list[str] = []

    @given(st.text(max_size=8))
    def probe(text: str) -> None:
        drawn.append(text)

    probe()
    return drawn


def test_a_tests_examples_do_not_depend_on_which_local_modules_are_imported(tmp_path, monkeypatch):
    """Hypothesis mines literals from every imported module of the tree; a new one must not move a single example."""
    before = _examples()
    module = tmp_path / "local_literals.py"
    module.write_text("WORDS = (" + ", ".join(repr(f"zq{i}") for i in range(200)) + ")\n")
    spec = importlib.util.spec_from_file_location("local_literals", module)
    assert spec is not None
    assert spec.loader is not None
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    monkeypatch.setitem(sys.modules, "local_literals", loaded)
    assert _examples() == before


def test_loading_the_profile_fails_loudly_when_hypothesis_moves_the_pool(monkeypatch):
    monkeypatch.delattr(providers, "_get_local_constants")
    with pytest.raises(RuntimeError, match="has no _get_local_constants"):
        _hypothesis_profile.load()


@settings(derandomize=False)
@given(st.integers())
def _loose(n: int) -> None: ...


@seed(1)
@given(st.integers())
def _seeded(n: int) -> None: ...


@given(st.integers())
def _fixed(n: int) -> None: ...


def test_the_collection_hook_refuses_a_test_that_draws_unfixed_examples():
    items = [SimpleNamespace(nodeid=name, obj=fn) for name, fn in (("loose", _loose), ("seeded", _seeded))]
    with pytest.raises(pytest.UsageError) as refused:
        _hypothesis_profile.refuse_unfixed(items)
    assert "loose: derandomize=False" in str(refused.value)
    assert "seeded: @seed" in str(refused.value)
    plain = SimpleNamespace(nodeid="plain")  # an item with no function, as some collectors make
    _hypothesis_profile.refuse_unfixed([SimpleNamespace(nodeid="fixed", obj=_fixed), plain])


# -- the scan: what the hook can't see --------------------------------------------------------------------------------

_PROFILE_CALLS = {"load_profile", "register_profile"}


def _findings(source: str) -> list[str]:
    """Each place a test file would draw unfixed examples: derandomize set to anything but True, a Hypothesis
    ``seed``, or a profile loaded or registered outside the one profile module."""
    found = []
    for node in ast.walk(ast.parse(source)):
        if not isinstance(node, ast.Call):
            continue
        name = node.func.attr if isinstance(node.func, ast.Attribute) else getattr(node.func, "id", "")
        if name == "seed" or name in _PROFILE_CALLS:
            found.append(f"line {node.lineno}: {name}()")
        for kw in node.keywords:
            if kw.arg == "derandomize" and not (isinstance(kw.value, ast.Constant) and kw.value.value is True):
                found.append(f"line {node.lineno}: derandomize={ast.unparse(kw.value)}")
    return found


def _test_files() -> list[Path]:
    paths = tomllib.loads((ROOT / "pyproject.toml").read_text())["tool"]["pytest"]["ini_options"]["testpaths"]
    files = [ROOT / "conftest.py"] + [f for p in paths for f in sorted((ROOT / p).rglob("*.py"))]
    return [f.resolve() for f in files if f.resolve() not in (PROFILE_MODULE, Path(__file__).resolve())]


def test_no_test_file_seeds_derandomizes_off_or_loads_another_profile():
    files = _test_files()
    assert len(files) > 100  # every test path is read, spikes' too
    hits = [f"{f.relative_to(ROOT)}: {hit}" for f in files for hit in _findings(f.read_text())]
    assert not hits, "\n".join(hits)


@pytest.mark.parametrize(
    "source",
    [
        "@settings(derandomize=False)\ndef t(): ...",
        "settings(max_examples=5, derandomize=flag)",
        "@seed(1)\ndef t(): ...",
        "@hypothesis.seed(1)\ndef t(): ...",
        "settings.load_profile('ci')",
        "hypothesis.settings.register_profile('mine', derandomize=True)",
    ],
)
def test_the_scan_finds_each_way_to_draw_unfixed_examples(source):
    assert _findings(source)


def test_the_scan_passes_a_test_that_keeps_the_profile():
    kept = "@settings(max_examples=300, deadline=None, derandomize=True)\n@given(x=st.integers())\ndef t(x): ...\n"
    assert not _findings(kept)
