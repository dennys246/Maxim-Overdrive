"""The sealed set's archive, its encryption and its scoring (B95), on synthetic trees in ``tmp_path``.

No test here reads the sealed set. A real run file from outside it (a stage 1b tuning run) is copied into a tmp
tree under a ``runs/test*`` name to stand in for a sealed run, and two age keys made in ``tmp_path`` stand in for the
owner's Secure Enclave key and recovery identity.
"""

from __future__ import annotations

import ast
import hashlib
import io
import json
import re
import subprocess
import sys
import tarfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest

from tests._gitutil import git, isolated_env
from tests._records import _load
from tests.conftest import ALL_TIERS

spec_corpus = _load("spec_corpus")
sealed_set = _load("sealed_set")
age_cli = _load("age_cli")
seal_set = _load("seal_set")
score_sealed = _load("score_sealed")

RUNS = "spikes/specgen1b/runs"
STAND_IN = "k04/p04-tuning-k04-R-B0.jsonl"  # a tuning run outside the sealed set, standing in for a test run
GATE_RUN = "k02/p02-tuning-k02-S-B0.jsonl"
SLOW = "about 10 s: it judges the stand-in's calls and seals with age; set MAXIM_OVERDRIVE_ALL_TIERS=1"


class _Stdin:
    """A stdin that is a terminal, as the owner's is, or isn't, as a session's isn't."""

    def __init__(self, tty: bool) -> None:
        self.tty = tty

    def isatty(self) -> bool:
        return self.tty


@pytest.fixture
def terminal(monkeypatch):
    monkeypatch.setattr(sys, "stdin", _Stdin(True))


def _env() -> dict[str, str]:
    return isolated_env()


def _keygen(path: Path) -> str:
    """A throwaway age identity at ``path``; its recipient."""
    keygen = age_cli.binary(_env()).parent / "age-keygen"
    subprocess.run([str(keygen), "-o", str(path)], env=_env(), capture_output=True, check=True)
    return next(line.split(": ")[1] for line in path.read_text().splitlines() if line.startswith("# public key"))


def _write(path: Path, data: bytes | str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data.encode() if isinstance(data, str) else data)
    return path


def _tree(root: Path, *, runs: bool = True) -> Path:
    """A tree with a sealed set (labels/test and runs/test-x, the stand-in), a gate run and a gate-side label; with
    ``runs=False`` the two runs are placeholders, for a test that seals but never judges."""
    real = spec_corpus.STAGE1B_RUNS
    _write(root / RUNS / "test-x" / "p04.jsonl", (real / STAND_IN).read_bytes() if runs else "{}\n")
    _write(root / RUNS / "test-x" / "p04.spend.jsonl", "{}\n")
    _write(root / RUNS / GATE_RUN, (real / GATE_RUN).read_bytes() if runs else "{}\n")
    _write(root / "spikes/specgen1b/labels/test/owner.yaml", "labels: []\n")
    _write(root / "spikes/specgen1b/labels/tuning/owner.yaml", "labels: []\n")
    return root


def test_the_gate_never_takes_a_sealed_run_and_the_baseline_takes_only_them(tmp_path):
    runs = tmp_path / RUNS
    for rel in ("test-x/a.jsonl", "test.jsonl", "b/y.jsonl", "b/y.spend.jsonl", "b/test-z.jsonl", "c.jsonl", "d.txt"):
        _write(runs / rel, "{}\n")
    gate = [r.rel.removeprefix(RUNS + "/") for r in spec_corpus.gate_runs(runs)]
    sealed = [r.rel.removeprefix(RUNS + "/") for r in spec_corpus.sealed_runs(runs)]
    assert gate == ["b/test-z.jsonl", "b/y.jsonl", "c.jsonl"]  # a nested test* file is not the sealed set's
    assert sealed == ["test-x/a.jsonl", "test.jsonl"]


def test_the_gate_does_not_look_inside_a_sealed_entry(tmp_path, monkeypatch):
    runs = tmp_path / RUNS
    for rel in ("b/y.jsonl", "test-x/a.jsonl", "test.jsonl"):
        _write(runs / rel, "{}\n")
    looked: list[str] = []
    rglob = Path.rglob

    def spy(self: Path, pattern: str):  # every folder the collector walks, and every file it stats
        looked.append(self.name)
        return rglob(self, pattern)

    monkeypatch.setattr(Path, "rglob", spy)
    assert [r.rel for r in spec_corpus.gate_runs(runs)] == [f"{RUNS}/b/y.jsonl"]
    assert looked == ["b"]


def test_a_pack_is_the_same_bytes_for_the_same_files_and_unpacks_to_them(tmp_path):
    root = _tree(tmp_path)
    paths = sealed_set.files(root)
    first = sealed_set.pack(paths, root)
    for p in paths:
        p.touch()  # a new mtime changes nothing
    assert sealed_set.pack(list(reversed(paths)), root) == first
    members = sealed_set.unpack(first)
    assert [m.rel for m in members] == [p.relative_to(root).as_posix() for p in paths]
    assert members[-1].name == "p04.spend.jsonl"
    assert all(m.read_text() == (root / m.rel).read_text() for m in members)
    assert sealed_set.counts([m.rel for m in members]) == {
        "spikes/specgen1b/labels/test": 1,
        "spikes/specgen1b/runs/test-x": 2,
    }


def test_the_set_is_its_two_entries_and_a_link_in_it_is_refused(tmp_path):
    root = _tree(tmp_path)
    assert [p.relative_to(root).as_posix() for p in sealed_set.entries(root)] == [
        "spikes/specgen1b/labels/test",
        f"{RUNS}/test-x",
    ]
    (root / RUNS / "test-x" / "link").symlink_to(root / "elsewhere")
    with pytest.raises(sealed_set.SealedSetError, match="a link"):
        sealed_set.files(root)


def test_an_empty_tree_has_no_sealed_set(tmp_path):
    assert sealed_set.entries(tmp_path) == []


def _tar(*members: tarfile.TarInfo, data: bytes = b"x") -> bytes:
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w") as tar:
        for info in members:
            if info.isfile():
                info.size = len(data)
            tar.addfile(info, io.BytesIO(data) if info.isfile() else None)
    return buffer.getvalue()


def _info(name: str, kind: bytes = tarfile.REGTYPE) -> tarfile.TarInfo:
    info = tarfile.TarInfo(name)
    info.type = kind
    return info


@pytest.mark.parametrize(
    ("members", "data"),
    [
        ((_info("d", tarfile.DIRTYPE),), b"x"),
        ((_info("/abs"),), b"x"),
        ((_info("a/../../up"),), b"x"),
        ((_info("a"), _info("a")), b"x"),
        ((_info("l", tarfile.SYMTYPE),), b"x"),
    ],
    ids=["directory", "absolute", "climbs", "repeats", "link"],
)
def test_an_archive_member_that_is_not_a_plain_relative_new_file_is_refused(members, data):
    with pytest.raises(sealed_set.SealedSetError, match="not a plain, relative, new file"):
        sealed_set.unpack(_tar(*members, data=data))


def test_a_member_that_is_not_utf8_is_refused():
    with pytest.raises(sealed_set.SealedSetError, match="not UTF-8"):
        sealed_set.unpack(_tar(_info("a"), data=b"\xff"))


def test_a_member_reads_only_as_utf8():
    with pytest.raises(sealed_set.SealedSetError, match="UTF-8, not latin-1"):
        sealed_set.Member("a/b.jsonl", "x").read_text("latin-1")


def test_an_archive_that_is_not_a_tar_is_refused_by_name():
    with pytest.raises(sealed_set.SealedSetError, match="not a tar"):
        sealed_set.unpack(b"not a tar, and longer than one block" * 20)


def test_a_member_formats_as_its_path_alone():
    member = sealed_set.Member("a/b.jsonl", "the sealed text")
    assert str(member) == f"{member}" == "a/b.jsonl"
    assert "sealed text" not in repr(member)


def test_anything_raised_while_reading_the_sealed_runs_is_named_by_its_type_alone(monkeypatch):
    member = sealed_set.Member("a/b.jsonl", '{"raw": "the sealed text"}')

    def reader(bounds, files):
        for run in files:
            raise ValueError(f"{run.source!r}: cannot read {run.source.read_text()}")
        yield from ()

    monkeypatch.setattr(spec_corpus, "_stage1b", reader)
    with pytest.raises(spec_corpus.CorpusError) as caught:
        spec_corpus.sealed_calls([spec_corpus.RunFile(member.rel, member)])
    assert str(caught.value) == "reading the sealed runs raised ValueError; its text is withheld"


def test_a_manifest_round_trips_and_its_reader_refuses_any_other(tmp_path):
    path = tmp_path / "manifest.json"
    manifest = sealed_set.Manifest("a" * 64, "b" * 64, {"spikes/specgen1b/runs/test-x": 2})
    sealed_set.write_manifest(path, manifest)
    assert sealed_set.read_manifest(path) == manifest
    good = json.loads(path.read_text())
    bad = [
        {**good, "version": 2},
        [good],
        {**good, "extra": 1},
        {**good, "tar_sha256": 1},
        {**good, "files": {"x": 1.0}},
        {**good, "files": {"x": True}},
        {**good, "files": []},
    ]
    for body in bad:
        path.write_text(json.dumps(body))
        with pytest.raises(sealed_set.SealedSetError):
            sealed_set.read_manifest(path)
    path.write_text("{")
    with pytest.raises(sealed_set.SealedSetError, match="not JSON"):
        sealed_set.read_manifest(path)
    with pytest.raises(sealed_set.SealedSetError, match="not sealed"):
        sealed_set.read_manifest(tmp_path / "absent.json")


def test_a_redacted_judgement_names_a_raising_call_by_its_key_alone():
    call = spec_corpus.Call("s", {"secret": "the spec's text"}, (0.0, 0.0, 0.0), 0.1)

    def place(spec, offset, dx_m):
        raise ValueError(f"bad spec {spec}")

    with pytest.raises(spec_corpus.CorpusError) as caught:
        spec_corpus._verdict(place, call, redact=True)
    assert call.key in str(caught.value)
    assert "secret" not in str(caught.value)
    with pytest.raises(ValueError, match="secret"):
        spec_corpus._verdict(place, call, redact=False)


def test_a_verdict_fixture_round_trips_and_its_reader_refuses_any_other(tmp_path):
    path = tmp_path / "v.json"
    summary = spec_corpus.Summary(2, {"accepted": 2}, "d" * 64)
    spec_corpus.write_summary(path, summary, recorded_at="x")
    assert spec_corpus.read_summary(path) == summary
    good = json.loads(path.read_text())
    bad = [
        {**good, "version": 2},
        [good],
        {**good, "extra": 1},
        {k: v for k, v in good.items() if k != "counts"},
        {**good, "calls": 2.0},
        {**good, "verdicts_sha256": None},
        {**good, "counts": {"accepted": True}},
        {**good, "counts": []},
    ]
    for body in bad:
        path.write_text(json.dumps(body))
        with pytest.raises(spec_corpus.CorpusError):
            spec_corpus.read_summary(path)
    path.write_text("{")
    with pytest.raises(spec_corpus.CorpusError, match="not JSON"):
        spec_corpus.read_summary(path)


def _fake_age(tmp_path: Path, script: str) -> dict[str, str]:
    fake = _write(tmp_path / "bin" / "age", f"#!/bin/sh\n{script}\n")
    fake.chmod(0o755)
    return {**_env(), "AGE": str(fake)}


def test_age_is_refused_when_missing_the_wrong_version_or_failing(tmp_path):
    with pytest.raises(age_cli.AgeError, match="no age binary"):
        age_cli.binary({"PATH": str(tmp_path)})
    with pytest.raises(age_cli.AgeError, match="not the pinned"):
        age_cli.version(_fake_age(tmp_path, "echo v1.3.1"))
    pinned_then_fails = f'[ "$1" = --version ] && echo {age_cli.pinned_version()} && exit 0; echo no key >&2; exit 3'
    with pytest.raises(age_cli.AgeError, match="age -d exited 3: no key"):
        age_cli.decrypt(tmp_path / "a", tmp_path / "k", env=_fake_age(tmp_path, pinned_then_fails))
    with pytest.raises(age_cli.AgeError, match="not the pinned"):  # decrypt checks the version before it decrypts
        age_cli.decrypt(tmp_path / "a", tmp_path / "k", env=_fake_age(tmp_path, "echo v1.3.1"))
    with pytest.raises(age_cli.AgeError, match="no recipients"):
        age_cli.encrypt(b"x", [], env=_env())
    assert age_cli.version(_env()) == age_cli.pinned_version()


def _repository(root: Path, *, gate_fixture: str, runs: bool = True) -> Path:
    """A git repository holding the synthetic set and ``gate_fixture`` as its corpus fixture; the fixture's path."""
    _tree(root, runs=runs)
    gate = _write(root / "tests/fixtures/imagination/corpus_verdicts.json", gate_fixture)
    git(root, "init", "-q")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "tree")
    return gate


def _sealed_calls(root: Path) -> Any:
    return spec_corpus.sealed_calls(spec_corpus.sealed_runs(root / RUNS))


def _no_stage1(bounds: Any) -> Any:
    """Stage 1's calls left out: they are the same on both sides of the split, and judging them takes a minute."""
    return iter(())


@dataclass(frozen=True)
class Sealed:
    """A repository sealed as the owner would seal it: its fixtures, both halves, the manifest, an identity and what
    the seal staged."""

    root: Path
    fixtures: Any
    gate_half: Any
    sealed_half: Any
    manifest: Any
    identities: tuple[Path, Path]
    staged: list[str]


@pytest.fixture(scope="module")
def sealed(tmp_path_factory: pytest.TempPathFactory) -> Sealed:
    """The synthetic set's corpus fixture made over both halves, split by ``--baseline``, then sealed to two keys."""
    tmp = tmp_path_factory.mktemp("sealed")
    root = tmp / "repo"
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(spec_corpus, "_stage1", _no_stage1)
        _tree(root)
        whole = spec_corpus.judge(spec_corpus.union(spec_corpus.corpus_calls(root / RUNS), _sealed_calls(root)),
                                  redact=False)  # fmt: skip
        body = {"version": 1, "recorded_at": "2109aa1", "calls": whole.calls,
                "verdicts_sha256": whole.sha256, "counts": whole.counts}  # fmt: skip
        gate = _repository(root, gate_fixture=json.dumps(body))
        keys = [tmp / "se.key", tmp / "recovery.key"]
        recipients = [_keygen(k) for k in keys]
        fixtures = score_sealed.Fixtures(gate, gate.with_name("sealed_verdicts.json"))
        gate_half, sealed_half = score_sealed.baseline(fixtures, runs=root / RUNS)
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "baseline")
        manifest = seal_set.seal(root, recipients, env=_env())
    staged = sorted(git(root, "diff", "--cached", "--name-status").stdout.splitlines())
    return Sealed(root, fixtures, gate_half, sealed_half, manifest, (keys[0], keys[1]), staged)


SEALED_DIR = "spikes/specgen1b/sealed"
ARCHIVE = f"{SEALED_DIR}/test.tar.age"
MANIFEST = f"{SEALED_DIR}/manifest.json"


@pytest.mark.slow
@pytest.mark.skipif(not ALL_TIERS, reason=SLOW)
def test_the_baseline_splits_the_fixture_into_the_halves_it_reports(sealed):
    assert sealed.sealed_half.calls > 0
    assert sealed.gate_half.calls > 0
    assert spec_corpus.read_summary(sealed.fixtures.sealed) == sealed.sealed_half
    assert spec_corpus.read_summary(sealed.fixtures.gate) == sealed.gate_half


@pytest.mark.slow
@pytest.mark.skipif(not ALL_TIERS, reason=SLOW)
def test_seal_encrypts_the_set_and_stages_the_plaintexts_removal(sealed):
    labels = "spikes/specgen1b/labels/test"
    assert sealed.manifest.files == {labels: 1, f"{RUNS}/test-x": 2}
    assert sealed_set.entries(sealed.root) == []  # the plaintext is gone from the tree
    assert sealed.staged == [
        f"A\t{MANIFEST}",
        f"A\t{ARCHIVE}",
        f"D\t{labels}/owner.yaml",
        f"D\t{RUNS}/test-x/p04.jsonl",
        f"D\t{RUNS}/test-x/p04.spend.jsonl",
    ]
    stand_in = (spec_corpus.STAGE1B_RUNS / STAND_IN).read_bytes()
    assert stand_in[:64] not in (sealed.root / ARCHIVE).read_bytes()  # not in the clear


@pytest.mark.slow
@pytest.mark.skipif(not ALL_TIERS, reason=SLOW)
def test_score_decrypts_with_either_key_and_matches_the_baseline(sealed):
    for identity in sealed.identities:  # the Secure Enclave key's stand-in, then the recovery identity's
        got = score_sealed.score(sealed.root / ARCHIVE, sealed.root / MANIFEST, identity,
                                 fixture=sealed.fixtures.sealed, env=_env())  # fmt: skip
        assert got == sealed.sealed_half
    assert not list(sealed.fixtures.gate.parent.glob("*.new"))  # the baseline's halves were moved into place


@pytest.mark.slow
@pytest.mark.skipif(not ALL_TIERS, reason=SLOW)
def test_score_refuses_a_wrong_key_moved_verdicts_and_a_changed_archive(sealed, tmp_path):
    archive = _write(tmp_path / "a.age", (sealed.root / ARCHIVE).read_bytes())
    manifest, identity = sealed.root / MANIFEST, sealed.identities[0]
    other = tmp_path / "other.key"
    _keygen(other)
    with pytest.raises(age_cli.AgeError):
        score_sealed.score(archive, manifest, other, fixture=sealed.fixtures.sealed, env=_env())
    moved = json.loads(sealed.fixtures.sealed.read_text()) | {"verdicts_sha256": "0" * 64}
    fixture = _write(tmp_path / "moved.json", json.dumps(moved))
    with pytest.raises(spec_corpus.CorpusError, match="verdicts moved"):
        score_sealed.score(archive, manifest, identity, fixture=fixture, env=_env())
    data = bytearray(archive.read_bytes())
    data[-1] ^= 1
    archive.write_bytes(bytes(data))
    with pytest.raises(sealed_set.SealedSetError, match="archive's digest"):
        score_sealed.score(archive, manifest, identity, fixture=sealed.fixtures.sealed, env=_env())


def test_score_refuses_a_tar_whose_digest_is_not_the_manifests(tmp_path):
    key = tmp_path / "k"
    recipient = _keygen(key)
    archive = _write(tmp_path / "a.age", age_cli.encrypt(b"not the tar", [recipient], env=_env()))
    manifest = tmp_path / "m.json"
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    sealed_set.write_manifest(manifest, sealed_set.Manifest("0" * 64, digest, {}))
    with pytest.raises(sealed_set.SealedSetError, match="decrypted tar"):
        score_sealed.score(archive, manifest, key, fixture=tmp_path / "f.json", env=_env())


@pytest.mark.slow
@pytest.mark.skipif(not ALL_TIERS, reason=SLOW)
def test_the_baseline_writes_nothing_unless_its_halves_make_the_old_fixture(sealed, tmp_path, monkeypatch):
    monkeypatch.setattr(spec_corpus, "_stage1", _no_stage1)
    root = tmp_path / "repo"
    _tree(root)
    moved = {"version": 1, "recorded_at": "x", "calls": sealed.gate_half.calls + sealed.sealed_half.calls,
             "verdicts_sha256": "0" * 64, "counts": {}}  # fmt: skip
    gate = _write(root / "tests/fixtures/imagination/corpus_verdicts.json", json.dumps(moved))
    fixtures = score_sealed.Fixtures(gate, gate.with_name("sealed_verdicts.json"))
    with pytest.raises(spec_corpus.CorpusError, match="nothing written"):
        score_sealed.baseline(fixtures, runs=root / RUNS)
    assert not fixtures.sealed.exists()
    assert json.loads(gate.read_text()) == moved


def test_the_baseline_refuses_a_tree_with_no_sealed_calls(tmp_path):
    root = tmp_path / "repo"
    _write(root / RUNS / GATE_RUN, "{}\n")
    body = {"version": 1, "recorded_at": "x", "calls": 0, "verdicts_sha256": "0" * 64, "counts": {}}
    gate = _write(root / "tests/fixtures/imagination/corpus_verdicts.json", json.dumps(body))
    with pytest.raises(sealed_set.SealedSetError, match="no calls"):
        score_sealed.baseline(score_sealed.Fixtures(gate, tmp_path / "s.json"), runs=root / RUNS)


def test_seal_refuses_until_everything_is_ready(tmp_path):
    root = tmp_path / "repo"
    _repository(root, gate_fixture="{}\n", runs=False)
    keys = [_keygen(tmp_path / "a.key"), _keygen(tmp_path / "b.key")]
    with pytest.raises(sealed_set.SealedSetError, match="1 recipient"):
        seal_set.seal(root, keys[:1], env=_env())
    with pytest.raises(sealed_set.SealedSetError, match="no sealed verdict baseline"):
        seal_set.seal(root, keys, env=_env())
    _write(root / "stray.txt", "x")
    with pytest.raises(sealed_set.SealedSetError, match="not clean"):
        seal_set.seal(root, keys, env=_env())
    (root / "stray.txt").unlink()
    _write(root / ARCHIVE, b"x")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "an archive")
    with pytest.raises(sealed_set.SealedSetError, match="exists already"):
        seal_set.seal(root, keys, env=_env())


def _ready(root: Path) -> None:
    """A repository ready to seal: the set (placeholder runs), a corpus fixture and the sealed baseline, committed."""
    _repository(root, gate_fixture="{}\n", runs=False)
    _write(root / seal_set.BASELINE.relative_to(spec_corpus.ROOT), "{}\n")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "baseline")


def test_seal_refuses_an_ignored_file_in_the_set_that_git_would_leave_in_the_clear(tmp_path):
    """An untracked file fails the clean-tree check; an ignored one (a global excludes file's ``.DS_Store``) doesn't."""
    root = tmp_path / "repo"
    _ready(root)
    _write(root / ".git/info/exclude", "*.bin\n")
    _write(root / RUNS / "test-x" / "stray.bin", "text git ignores")
    keys = [_keygen(tmp_path / "a.key"), _keygen(tmp_path / "b.key")]
    with pytest.raises(sealed_set.SealedSetError, match="1 untracked or ignored file") as caught:
        seal_set.seal(root, keys, env=_env())
    assert "stray" not in str(caught.value)
    assert not (root / ARCHIVE).exists()


def test_the_archive_decrypts_with_either_key_to_the_tar_its_manifest_names(tmp_path):
    root = tmp_path / "repo"
    _ready(root)
    keys = [tmp_path / "se.key", tmp_path / "recovery.key"]
    manifest = seal_set.seal(root, [_keygen(k) for k in keys], env=_env())
    for key in keys:
        tar = age_cli.decrypt(root / ARCHIVE, key, env=_env())
        assert hashlib.sha256(tar).hexdigest() == manifest.tar_sha256


def test_seal_refuses_a_set_it_could_not_score_before_writing_anything(tmp_path):
    root = tmp_path / "repo"
    _write(root / RUNS / "test-x" / "binary.jsonl", b"\xff")
    _ready(root)
    keys = [_keygen(tmp_path / "a.key"), _keygen(tmp_path / "b.key")]
    with pytest.raises(sealed_set.SealedSetError, match="not UTF-8"):
        seal_set.seal(root, keys, env=_env())
    assert not (root / ARCHIVE).exists()
    assert git(root, "status", "--porcelain").stdout == ""


def test_seal_refuses_a_tree_with_no_sealed_files(tmp_path):
    root = tmp_path / "repo"
    _write(root / "tests/fixtures/imagination/sealed_verdicts.json", "{}\n")
    git(root, "init", "-q")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "tree")
    with pytest.raises(sealed_set.SealedSetError, match="no files"):
        seal_set.seal(root, ["age1a", "age1b"], env=_env())


def test_each_command_refuses_a_caller_without_a_terminal(capsys, tmp_path, monkeypatch):
    """A session's shell has no terminal, so neither command reads the set there, whatever it is given. Stdin is set
    here rather than left to pytest's, and the commands' work is replaced, so a run with ``-s`` in a real terminal
    still reads nothing."""
    monkeypatch.setattr(sys, "stdin", _Stdin(False))
    for module, work in ((seal_set, "seal"), (score_sealed, "baseline"), (score_sealed, "score")):
        monkeypatch.setattr(module, work, _raise(AssertionError(f"{work} ran without a terminal")))
    assert seal_set.main(["--recipient", "age1se1x", "--recipient", "age1y"], env=_env(), root=tmp_path) == 1
    assert (
        capsys.readouterr().err
        == "seal_set: refused: not a terminal: only the owner runs this, in their own terminal\n"
    )
    assert score_sealed.main(["--baseline"]) == 1
    assert "score_sealed: refused: not a terminal" in capsys.readouterr().err
    monkeypatch.setattr(sys, "stdin", None)  # started with stdin closed
    assert score_sealed.main(["--identity", "id"]) == 1
    assert "score_sealed: refused: not a terminal" in capsys.readouterr().err


@pytest.mark.parametrize("recipients", [[], ["age1a", "age1b"], ["age1se1a", "age1se1b"], ["age1se1a"]])
def test_the_owners_seal_takes_a_secure_enclave_key_and_a_recovery_key(capsys, tmp_path, terminal, recipients):
    argv = [arg for r in recipients for arg in ("--recipient", r)]
    assert seal_set.main(argv, env=_env(), root=tmp_path) == 1
    assert "give one age1se1... Secure Enclave recipient" in capsys.readouterr().err


def test_the_owners_seal_runs_git_without_the_callers_git_variables(tmp_path, terminal, monkeypatch):
    seen = {}
    manifest = sealed_set.Manifest("a" * 64, "b" * 64, {"x": 2})
    monkeypatch.setattr(seal_set, "seal", lambda root, recipients, *, env: seen.update(env) or manifest)
    env = {**_env(), "GIT_DIR": str(tmp_path / "elsewhere")}
    assert seal_set.main(["--recipient", "age1se1a", "--recipient", "age1b"], env=env, root=tmp_path) == 0
    assert "GIT_DIR" not in seen


def test_each_command_prints_a_refusal_as_its_message_and_exits_1(capsys, monkeypatch, tmp_path, terminal):
    argv = ["--recipient", "age1se1a", "--recipient", "age1b"]
    monkeypatch.setattr(seal_set, "seal", _raise(sealed_set.SealedSetError("the tree is not clean")))
    assert seal_set.main(argv, env=_env(), root=tmp_path) == 1
    assert "seal_set: refused: the tree is not clean" in capsys.readouterr().err
    monkeypatch.setattr(score_sealed, "score", _raise(spec_corpus.CorpusError("the call with key k raised")))
    assert score_sealed.main(["--identity", "id"], env=_env()) == 1
    assert capsys.readouterr().err == "score_sealed: refused: the call with key k raised\n"
    monkeypatch.setattr(score_sealed, "baseline", _raise(sealed_set.SealedSetError("no calls")))
    assert score_sealed.main(["--baseline"]) == 1


def _raise(exc):
    def f(*args, **kwargs):
        raise exc

    return f


def test_seal_reports_a_git_failure_by_its_exit_status_alone(capsys, monkeypatch, tmp_path, terminal):
    refusal = subprocess.CalledProcessError(128, ["git", "status"], stderr=b"fatal: names a sealed file")
    monkeypatch.setattr(seal_set, "seal", _raise(refusal))
    assert seal_set.main(["--recipient", "age1se1a", "--recipient", "age1b"], env=_env(), root=tmp_path) == 1
    assert capsys.readouterr().err == "seal_set: refused: git status exited 128\n"


def test_each_command_reports_counts_and_digests_on_success(capsys, monkeypatch, tmp_path, terminal):
    summary = spec_corpus.Summary(3, {"accepted": 3}, "d" * 64)
    monkeypatch.setattr(score_sealed, "baseline", lambda fixtures: (summary, summary))
    assert score_sealed.main(["--baseline"]) == 0
    assert "gate: 3 calls, digest " + "d" * 64 in capsys.readouterr().out
    monkeypatch.setattr(score_sealed, "score", lambda *a, **k: summary)
    assert score_sealed.main(["--identity", "id"], env=_env()) == 0
    assert "match the baseline" in capsys.readouterr().out
    manifest = sealed_set.Manifest("a" * 64, "b" * 64, {"x": 2})
    monkeypatch.setattr(seal_set, "seal", lambda *a, **k: manifest)
    assert seal_set.main(["--recipient", "age1se1a", "--recipient", "age1b"], env=_env(), root=tmp_path) == 0
    out = capsys.readouterr().out
    assert "sealed 2 files" in out
    assert "archive sha256: " + "b" * 64 in out


OWNER_NAMES = {"age_cli", "sealed_set", "seal_set", "score_sealed", "sealed_runs", "sealed_calls"}


def _names_the_owners_code(tree: ast.AST) -> list[str]:
    """Every way a module reaches the owner's code: an import or a name, an attribute, or a string (``_load``,
    ``import_module``) that is one of ``OWNER_NAMES``; the archive's name; or ``_runs(..., sealed=True)``."""
    found = []
    for node in ast.walk(tree):
        names: list[str] = []
        if isinstance(node, ast.Import):
            names = [a.name.split(".")[0] for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            names = [(node.module or "").split(".")[0], *(a.name for a in node.names)]
        elif isinstance(node, ast.Attribute):
            names = [node.attr]
        elif isinstance(node, ast.Name):
            names = [node.id]
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            names = [node.value] + (["test.tar.age"] if "test.tar.age" in node.value else [])
        elif isinstance(node, ast.keyword) and node.arg == "sealed":
            names = ["sealed="]
        found += [n for n in names if n in OWNER_NAMES or n in ("test.tar.age", "sealed=")]
    return found


def test_only_the_owners_commands_read_the_sealed_set_or_run_age():
    """No code but the two commands, their modules and this test reaches the sealed runs' reader, the archive or
    ``age_cli``, by any import, name, attribute or string."""
    root = spec_corpus.ROOT
    allowed = {f"scripts/{n}.py" for n in ("spec_corpus", "sealed_set", "age_cli", "seal_set", "score_sealed")}
    allowed |= {"tests/test_sealed_set.py", "tests/test_install_age.py"}  # the latter reads only the pinned version
    found = {}
    for top in ("src", "scripts", "tests", "spikes/specgen", "spikes/slice", "spikes/slice2", "spikes/specgen1c"):
        for path in sorted((root / top).rglob("*.py")):
            rel = path.relative_to(root).as_posix()
            hits = _names_the_owners_code(ast.parse(path.read_text(encoding="utf-8")))
            if rel not in allowed and hits:
                found[rel] = hits
    assert found == {}


@pytest.mark.parametrize(
    "source",
    ["import age_cli", "from age_cli import decrypt", "x = _load('sealed_set')", "spec_corpus.sealed_runs",
     "spec_corpus._runs(r, sealed=True)", "p = 'spikes/specgen1b/sealed/test.tar.age'"],
)  # fmt: skip
def test_the_owners_code_is_found_however_a_module_reaches_it(source):
    assert _names_the_owners_code(ast.parse(source))


def test_age_is_found_as_AGE_then_the_pinned_install_under_HOME_then_PATH(tmp_path):
    on_path = _write(tmp_path / "bin" / "age", "")
    on_path.chmod(0o755)  # which() takes only an executable
    home = tmp_path / "home"
    pinned = _write(age_cli.default_binary(home), "")
    named = _write(tmp_path / "named" / "age", "")
    assert age_cli.binary({"AGE": str(named), "HOME": str(home), "PATH": str(on_path.parent)}) == named
    assert age_cli.binary({"HOME": str(home), "PATH": str(on_path.parent)}) == pinned
    assert age_cli.binary({"HOME": str(tmp_path / "elsewhere"), "PATH": str(on_path.parent)}) == on_path


def test_the_pinned_install_is_named_by_the_pin_files_version(tmp_path):
    version = age_cli.pinned_version()
    assert re.fullmatch(r"v\d+\.\d+\.\d+", version)
    assert age_cli.default_binary(tmp_path).parts[-3:] == (version, "age", "age")
    assert age_cli.pinned_version(_write(tmp_path / "ok.env", "# a comment\n\nAGE_VERSION=v9.9.9\n")) == "v9.9.9"
    with pytest.raises(age_cli.AgeError, match="names no AGE_VERSION"):
        age_cli.pinned_version(_write(tmp_path / "age.env", "OTHER=1\n"))
    with pytest.raises(age_cli.AgeError, match="line 1 isn't KEY=value"):
        age_cli.pinned_version(_write(tmp_path / "bad.env", "AGE_VERSION = v1\n"))


def test_an_attempt_whose_reply_does_not_parse_reaches_no_place_call():
    """Both stages end an unparsable attempt before ``place``; the gate's half may not hold such a reply."""
    bounds = spec_corpus._Bounds()
    arm = next(iter(spec_corpus._arms()["arms"]))
    attempt = {"raw": "not a reply", "finish": "stop"}
    assert spec_corpus._stage1_spec(attempt, arm, spec_corpus._arms(), bounds) is None
    b0 = spec_corpus._spike("specgen1b.arms").ARMS["B0"]
    assert spec_corpus._stage1b_spec(attempt, b0, {"schema_digest": None}, None, bounds) is None


def test_a_spike_module_puts_the_spikes_folder_on_the_path_first(monkeypatch):
    monkeypatch.setattr(sys, "path", [p for p in sys.path if p != str(spec_corpus.SPIKES)])
    assert spec_corpus._spike.__wrapped__("protocol").__name__ == "protocol"
    assert sys.path[0] == str(spec_corpus.SPIKES)


@pytest.mark.parametrize("failing", ["rm", "add"])
def test_a_git_refusal_while_staging_leaves_the_tree_as_it_was(tmp_path, monkeypatch, failing):
    root = tmp_path / "repo"
    _ready(root)
    keys = [_keygen(tmp_path / "a.key"), _keygen(tmp_path / "b.key")]
    real = seal_set.Git.run

    def refusing(self, *args, check=True):
        if args[0] == failing:
            raise subprocess.CalledProcessError(128, ["git", *args], stderr=b"fatal: names a sealed file")
        return real(self, *args, check=check)

    monkeypatch.setattr(seal_set.Git, "run", refusing)
    with pytest.raises(sealed_set.SealedSetError, match=f"git {failing} exited 128; nothing is sealed") as caught:
        seal_set.seal(root, keys, env=_env())
    assert "sealed file" not in str(caught.value)
    assert git(root, "status", "--porcelain").stdout == ""
    assert len(sealed_set.entries(root)) == 2


def test_a_failed_restore_after_a_git_refusal_says_the_tree_may_be_half_staged(tmp_path, monkeypatch):
    root = tmp_path / "repo"
    _ready(root)
    keys = [_keygen(tmp_path / "a.key"), _keygen(tmp_path / "b.key")]
    real = seal_set.Git.run

    def refusing(self, *args, check=True):
        if args[0] in ("add", "restore"):
            raise subprocess.CalledProcessError(128, ["git", *args], stderr=b"fatal: names a sealed file")
        return real(self, *args, check=check)

    monkeypatch.setattr(seal_set.Git, "run", refusing)
    with pytest.raises(sealed_set.SealedSetError, match="git add exited 128, then git restore exited 128") as c:
        seal_set.seal(root, keys, env=_env())
    assert "half-staged" in str(c.value)
    assert "sealed file" not in str(c.value)
