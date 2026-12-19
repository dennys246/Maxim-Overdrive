import copy
import shutil

import pytest
import yaml
from slice2_server import config


def _raw(name: str) -> dict:
    return yaml.safe_load((config.DATA / name).read_text())


def test_the_shipped_files_load() -> None:
    c = config.load()
    assert c.body.substeps == 8
    assert c.kindle.reach_m > 0
    assert c.heat.warn_c < c.heat.trip_c
    assert set(c.fuel.objects) == {"crate", "crate_far", "pallet", "dumpster", "stall"}
    assert c.fuel.fire.ambient_c == 20.0
    assert c.room.outdoor_c == c.fuel.fire.ambient_c, "the plume and the skins read one outdoor air"
    assert c.room.room.fan_flow_kg_s > 0


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda r: r.update(version="slice2-0"), "version"),  # the leaky room's layout
        (lambda r: r.pop("rack"), "top-level"),
        (lambda r: r["room"].pop("capacity_j_k"), "missing"),
        (lambda r: r["room"].update(typo=1.0), "unknown"),
        (lambda r: r["room"].update(envelope_w_k=50.0), "unknown"),
        (lambda r: r["room"].update(fan_flow_kg_s=0.0), "finite positive"),
        (lambda r: r["room"].update(capacity_j_k=10**400), "finite positive"),  # the trust review's overflow
        (lambda r: r["rack"].update(heat_w=float("inf")), "finite positive"),
        (lambda r: r["rack"].update(trip_c="hot"), "finite positive"),
        (lambda r: r.update(intake={"max_excess_k": 800.0}), "top-level"),
        (lambda r: r.update(rack=[]), "mapping"),
        (lambda r: r["rack"].update(start_c=80.0), "would open tripped"),
    ],
)
def test_a_bad_room_file_is_refused_by_name(change, message: str) -> None:
    raw = copy.deepcopy(_raw("room.yaml"))
    change(raw)
    with pytest.raises(ValueError, match=message):
        config.parse_room(raw, outdoor_c=20.0)


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda r: r.update(version="slice-1"), "version"),
        (lambda r: r.update(extra=1), "top-level"),
        (lambda r: r["body"].pop("mass_kg"), "missing"),
        (lambda r: r["body"].update(typo_kg=1.0), "unknown"),
        (lambda r: r["body"].update(mass_kg=float("nan")), "finite positive"),
        (lambda r: r["body"].update(mass_kg=-1.0), "finite positive"),
        (lambda r: r["body"].update(mass_kg=True), "finite positive"),
        (lambda r: r["body"].update(substeps=2.5), "whole number"),
        (lambda r: r.update(kindle=[]), "mapping"),
        (lambda r: r["heat"].update(warn_c=90.0), "warn_c must be below trip_c"),
        (lambda r: r["heat"].pop("latent_j_kg"), "missing"),
        (lambda r: r.pop("strike"), "top-level"),
    ],
)
def test_a_bad_body_file_is_refused_by_name(change, message: str) -> None:
    raw = copy.deepcopy(_raw("body.yaml"))
    change(raw)
    with pytest.raises(ValueError, match=message):
        config.parse_body(raw)


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda r: r.update(version=0), "version"),
        (lambda r: r.pop("fire"), "top-level"),
        (lambda r: r["materials"]["wood"].pop("ignition_c"), "missing"),
        (lambda r: r["materials"]["wood"].update(ignition_c=-5.0), "finite positive"),
        (lambda r: r["objects"].update(crate=1.5), "at most 1"),
        (lambda r: r["objects"].update(crate="lots"), "finite positive"),
        (lambda r: r["fire"].update(ambient_c=20.0), "unknown"),
        (lambda r: r.update(objects=[]), "mapping"),
    ],
)
def test_a_bad_fuel_file_is_refused_by_name(change, message: str) -> None:
    raw = copy.deepcopy(_raw("fuel.yaml"))
    change(raw)
    with pytest.raises(ValueError, match=message):
        config.parse_fuel(raw, ambient_c=20.0)


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda r: r["vendor"].update(charges=1.5), "whole number"),
        (lambda r: r["vendor"].pop("stall_x"), "missing"),
        (lambda r: r["voice"].update(extra="x"), "keys must be"),
        (lambda r: r["voice"].update(max_words=2.5), "whole number"),
        (lambda r: r["voice"].update(persona="  "), "non-empty text"),
        (lambda r: r["canned"].pop("flee"), "exactly"),
        (lambda r: r["canned"].update(flee=[]), "non-empty list"),
        (lambda r: r["canned"].update(flee=[3]), "non-empty text"),
        # O199's hysteresis: each state's way out looser than its way in, or the vendor flips every tick.
        (lambda r: r["vendor"].update(flee_exit_flux_w_m2=r["vendor"]["flee_flux_w_m2"]), "flee_exit_flux_w_m2 must"),
        (lambda r: r["vendor"].update(warn_hold_range_m=r["vendor"]["warn_range_m"] - 0.1), "warn_hold_range_m must"),
        # Fix pass review EX3: an equal hold is no hysteresis at all, and was accepted.
        (lambda r: r["vendor"].update(warn_hold_range_m=r["vendor"]["warn_range_m"]), "warn_hold_range_m must"),
        (lambda r: r["vendor"].update(danger_steps=6.5), "whole number"),
    ],
)
def test_a_bad_npc_file_is_refused_by_name(change, message: str) -> None:
    raw = copy.deepcopy(_raw("npc.yaml"))
    change(raw)
    with pytest.raises(ValueError, match=message):
        config.parse_npc(raw)


def test_a_file_must_be_a_mapping() -> None:
    with pytest.raises(ValueError, match="mapping"):
        config.parse_body([])
    with pytest.raises(ValueError, match="mapping"):
        config.parse_fuel("fuel", ambient_c=20.0)


def test_a_duplicated_tunable_is_refused_not_silently_overridden(tmp_path) -> None:
    # Architecture N5: yaml.safe_load keeps the last of two equal keys, so a tuning edit could be silently lost.
    for name in ("body.yaml", "fuel.yaml", "npc.yaml", "room.yaml"):
        shutil.copy(config.DATA / name, tmp_path / name)
    body = (tmp_path / "body.yaml").read_text()
    (tmp_path / "body.yaml").write_text(body.replace("  mass_kg: 80.0\n", "  mass_kg: 80.0\n  mass_kg: 60.0\n", 1))
    with pytest.raises(ValueError, match=r"mass_kg|duplicate|repeated"):
        config.load(tmp_path)


def _numbers(data: object, path: tuple[str, ...] = ()) -> list[tuple[tuple[str, ...], float]]:
    """Every bounded number in the data files, by its path (the objects' burnable shares are bounded on their own)."""
    if isinstance(data, dict):
        return [n for key, item in data.items() if path[-1:] != ("objects",) for n in _numbers(item, (*path, key))]
    if isinstance(data, int | float) and not isinstance(data, bool):
        return [(path, float(data))]
    return []


NUMBERS = _numbers(config.raw())


def test_every_shipped_number_is_inside_its_bounds() -> None:
    """Slice 2's build review (delta 4, trust SF2): each field has a range, and the shipped data sits inside it."""
    assert len(NUMBERS) > 40, "a precondition: the walk finds the data's numbers"
    for path, value in NUMBERS:
        low, high = config.BOUNDS[path[-1]]
        assert low <= value <= high, path


@pytest.mark.parametrize("path", [path for path, _ in NUMBERS], ids=".".join)
def test_a_number_outside_its_bounds_is_refused(path: tuple[str, ...]) -> None:
    low, high = config.BOUNDS[path[-1]]
    for wrong in (low / 2, high * 2):
        data = copy.deepcopy(config.raw())
        held = data
        for key in path[:-1]:
            held = held[key]  # type: ignore[index]
        held[path[-1]] = wrong  # type: ignore[index]
        with pytest.raises(ValueError, match=f"{path[-1]}: must be (between|a whole number)"):
            config.parse(data)


def test_a_fuel_file_without_the_ais_fuels_is_refused() -> None:
    # Arch N4: the AI's tree names the stall and the dumpster; a fuel.yaml without one is refused at load, by name.
    files = config.raw()
    fuel = copy.deepcopy(files["fuel"])
    del fuel["objects"]["stall"]  # type: ignore[index]
    with pytest.raises(ValueError, match=r"objects \['stall'\] are named by the AI"):
        config.parse({**files, "fuel": fuel})


def test_the_ais_fuels_are_every_alley_spray_target() -> None:
    from slice2_server import ai  # noqa: PLC0415

    alley = {a.removeprefix("spray_") for a in ai.ACTS if a.startswith("spray_") and a != "spray_room"}
    assert set(ai.FUELS) == alley
