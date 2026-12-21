"""The locked stack builds the transports NPC inference goes through (inference_placement.md §2.2; O256, O257).

`openai_compatible`, every local model's transport, is pymaxim's `_OpenAIBackend`, which needs the `openai` package;
`anthropic`, a hosted model's, needs `anthropic`. Before the openai lock step the lockfiles held no `openai`, and
building the backend's client raised `OptionalDependencyError` (O229 (3); the status pass's executor,
`docs/design/reviews/inference_placement/status_executor.md`). Nothing here reaches the network: a local endpoint is a
loopback port that was bound and closed, and building a client opens no connection. Under `MAXIM_OFFLINE=1` pymaxim
refuses to build a lane that isn't in-process, so the build test fails there, loudly.
"""

from __future__ import annotations

import importlib.metadata
import os
import socket
import tomllib
from pathlib import Path
from typing import Any

import pytest
from packaging.requirements import Requirement

ROOT = Path(__file__).resolve().parents[1]
# What httpx reads from the environment when it builds a transport (trust_env): a SOCKS proxy or a missing
# certificate file there makes pymaxim's `_ensure_client` warn and return None, whatever the lock holds.
_AMBIENT = (
    "ALL_PROXY",
    "all_proxy",
    "HTTPS_PROXY",
    "https_proxy",
    "HTTP_PROXY",
    "http_proxy",
    "SSL_CERT_FILE",
    "SSL_CERT_DIR",
)
# Each SDK reads its own variables too (a base URL, a profile, custom headers): all of them go.
_SDK_ENV_PREFIXES = ("ANTHROPIC_", "OPENAI_")
# Each transport's SDK, by the pymaxim extra that declares it (pymaxim 1.3.5's `pyproject.toml`).
_TRANSPORT_SDKS = (("openai", "llm-openai"), ("anthropic", "llm-anthropic"))
_KEY_ENV = "OVERDRIVE_TEST_TRANSPORT_KEY"


def _closed_loopback_port() -> int:
    """A loopback port nothing listens on: bound to port 0 for a free one, then closed."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        port: int = s.getsockname()[1]
    return port


def _local_model() -> tuple[dict[str, Any], str]:
    base_url = f"http://127.0.0.1:{_closed_loopback_port()}/v1"
    entry = {"type": "openai_compatible", "base_url": base_url, "allow_local_endpoints": True, "api_key_env": _KEY_ENV}
    return entry, base_url


def _hosted_model() -> tuple[dict[str, Any], str]:
    return {"type": "anthropic", "api_key_env": _KEY_ENV}, "https://api.anthropic.com"


@pytest.mark.parametrize(("make_entry", "sdk"), [(_local_model, "openai"), (_hosted_model, "anthropic")])
def test_the_locked_stack_builds_each_transport_through_the_router(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, make_entry: Any, sdk: str
) -> None:
    from maxim.models.language.config import LLMConfig  # noqa: PLC0415 - the gate installs pymaxim
    from maxim.models.language.router import LLMRouter  # noqa: PLC0415 - the gate installs pymaxim

    for name in (*_AMBIENT, *(n for n in os.environ if n.startswith(_SDK_ENV_PREFIXES))):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.setenv(_KEY_ENV, "not-a-secret")
    entry, base_url = make_entry()
    # The router keeps a spend ledger; without a path it writes one under ~/.maxim.
    cfg = LLMConfig(providers={"m": entry}, routing={"cost_state_path": str(tmp_path / "cost_state.json")})
    router = LLMRouter(cfg)
    try:
        backend = router._get_backend_for_provider("m")  # the router's own dispatch on the entry's type
        assert backend is not None
        client = backend._ensure_client()  # raised OptionalDependencyError on the lock without the SDK
    finally:
        router.unload()

    assert client is not None, "no client: a key, a blocked base_url or httpx's environment refused it"
    assert type(client).__module__.split(".")[0] == sdk
    assert str(client.base_url).rstrip("/") == base_url


@pytest.mark.parametrize(("sdk", "extra"), _TRANSPORT_SDKS)
def test_each_locked_transport_sdk_meets_pymaxims_own_floor(sdk: str, extra: str) -> None:
    """Overdrive names each SDK itself (O256, O257), so a floor pymaxim raises reaches no resolver here: this does."""
    wanted = [
        r
        for r in map(Requirement, importlib.metadata.requires("pymaxim") or ())
        if r.name == sdk and r.marker is not None and r.marker.evaluate({"extra": extra})
    ]
    installed = importlib.metadata.version(sdk)

    assert wanted, f"pymaxim declares no {sdk} in its {extra} extra"
    assert all(r.specifier.contains(installed, prereleases=True) for r in wanted), (installed, wanted)


def test_each_transport_sdk_is_declared_in_the_maxim_extra() -> None:
    """An install of `.[maxim]` builds every transport (O257): the gate installs `dev` too, so only this can see it."""
    extras = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["optional-dependencies"]
    declared = {Requirement(r).name for r in extras["maxim"]}

    assert {sdk for sdk, _ in _TRANSPORT_SDKS} <= declared, declared
