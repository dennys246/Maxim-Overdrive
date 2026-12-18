"""Every Hypothesis test draws fixed examples (O193; CLAUDE.md, "Tests are deterministic and fast"): the profile is
loaded before any test, it empties the local-constants pool, the collection hook refuses a test that draws unfixed
examples, and no test file reaches past the hook (a ``@given`` inside a test body isn't collected, so it is
scanned)."""

from __future__ import annotations

import ast
import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Literal

import pytest
from hypothesis import HealthCheck, given, seed, settings
from hypothesis import strategies as st
from hypothesis.internal.conjecture import providers
from hypothesis.internal.constants_ast import Constants

from tests import _hypothesis_profile
from tests._testroots import gate_testpaths, root_test_files

ROOT = Path(__file__).resolve().parents[1]
PROFILE_MODULE = Path(_hypothesis_profile.__file__).resolve()


def test_every_test_runs_under_the_profile_with_fixed_examples_and_no_local_constants(request):
    # Hypothesis loads a copy named "<profile>-with-<level>-verbosity" under --hypothesis-verbosity
    assert settings.get_current_profile_name().startswith(_hypothesis_profile.PROFILE)
    current = settings()
    assert (current.derandomize, current.database, current.deadline) == (True, None, None)
    assert HealthCheck.too_slow in current.suppress_health_check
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


def test_loading_the_profile_clears_constants_a_draw_cached_before_it():
    key: tuple[Literal["string"], tuple[str, ...]] = ("string", ("a key no draw makes",))
    providers.CONSTANTS_CACHE[key] = (("cached",), ("mined",))
    _hypothesis_profile.load()
    assert key not in providers.CONSTANTS_CACHE


@settings(derandomize=False)
@given(st.integers())
def _loose(n: int) -> None: ...


@settings(deadline=200)
@given(st.integers())
def _timed(n: int) -> None: ...


@settings(suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(st.integers())
def _checked_for_time(n: int) -> None: ...


@seed(1)
@given(st.integers())
def _seeded(n: int) -> None: ...


@given(st.integers())
def _fixed(n: int) -> None: ...


def test_the_collection_hook_refuses_a_test_that_draws_unfixed_examples():
    tests = {"loose": _loose, "seeded": _seeded, "timed": _timed, "checked": _checked_for_time}
    with pytest.raises(pytest.UsageError) as refused:
        _hypothesis_profile.refuse_unfixed([SimpleNamespace(nodeid=name, obj=fn) for name, fn in tests.items()])
    found = str(refused.value)
    assert "loose: derandomize=False" in found
    assert "seeded: @seed" in found
    assert "timed: a deadline reads the wall clock" in found
    assert "checked: suppress_health_check must hold HealthCheck.too_slow" in found
    plain = SimpleNamespace(nodeid="plain")  # an item with no function, as some collectors make
    _hypothesis_profile.refuse_unfixed([SimpleNamespace(nodeid="fixed", obj=_fixed), plain])


# -- the scan: what the hook can't see --------------------------------------------------------------------------------

_PROFILE_CALLS = {"get_profile", "load_profile", "register_profile"}


def _is(value: ast.expr, constant: object) -> bool:
    return isinstance(value, ast.Constant) and value.value is constant


def _holds_too_slow(value: ast.expr) -> bool:
    """A health-check list that keeps ``too_slow`` suppressed: ``list(HealthCheck)``, or a literal naming it."""
    if isinstance(value, ast.Call) and ast.unparse(value) == "list(HealthCheck)":
        return True
    return isinstance(value, ast.List | ast.Tuple) and any(ast.unparse(e).endswith("too_slow") for e in value.elts)


def _keyword_findings(node: ast.Call, name: str) -> list[str]:
    found = []
    for kw in node.keywords:
        bad = (
            (kw.arg == "derandomize" and not _is(kw.value, True))
            or (name == "settings" and kw.arg in (None, "parent"))  # **values or a parent: the scan can't see them
            or (name == "settings" and kw.arg == "deadline" and not _is(kw.value, None))
            or (name == "settings" and kw.arg == "suppress_health_check" and not _holds_too_slow(kw.value))
            or (name == "randoms" and kw.arg == "use_true_random" and not _is(kw.value, False))
        )
        if bad:
            found.append(f"line {node.lineno}: {kw.arg or '**'}={ast.unparse(kw.value)}")
    return found


def _findings(source: str) -> list[str]:
    """Each place a test file would draw unfixed examples or read the wall clock: derandomize set to anything but
    True, a deadline, a health-check list without ``too_slow``, ``settings`` given a parent or ``**`` values, a
    Hypothesis ``seed``, true randomness, or a profile loaded or registered outside the one profile module."""
    found = []
    for node in ast.walk(ast.parse(source)):
        if not isinstance(node, ast.Call):
            continue
        name = node.func.attr if isinstance(node.func, ast.Attribute) else getattr(node.func, "id", "")
        if name == "seed" or name in _PROFILE_CALLS:
            found.append(f"line {node.lineno}: {name}()")
        if name == "settings" and node.args:  # settings(parent, ...): values the scan can't see
            found.append(f"line {node.lineno}: settings({ast.unparse(node.args[0])}, ...)")
        found += _keyword_findings(node, name)
    return found


def _test_files() -> list[Path]:
    files = [ROOT / f for f in root_test_files()] + [
        f for p in gate_testpaths() for f in sorted((ROOT / p).rglob("*.py"))
    ]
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
        "@settings(**{'derandomize': False})\ndef t(): ...",
        "@settings(loose_parent, max_examples=5)\ndef t(): ...",
        "@settings(parent=loose_parent)\ndef t(): ...",
        "@settings(settings.get_profile('ci'))\ndef t(): ...",
        "@settings(deadline=200)\ndef t(): ...",
        "@settings(suppress_health_check=[HealthCheck.function_scoped_fixture])\ndef t(): ...",
        "@settings(suppress_health_check=checks)\ndef t(): ...",
        "st.randoms(use_true_random=True)",
    ],
)
def test_the_scan_finds_each_way_to_draw_unfixed_examples(source):
    assert _findings(source)


def test_the_scan_passes_a_test_that_keeps_the_profile():
    kept = [
        "@settings(max_examples=300, deadline=None, derandomize=True)\n@given(x=st.integers())\ndef t(x): ...\n",
        "@settings(suppress_health_check=list(HealthCheck))\ndef t(): ...",
        "@settings(suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])\ndef t(): ...",
        "st.randoms(use_true_random=False)",
    ]
    assert not [source for source in kept if _findings(source)]
