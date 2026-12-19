"""The slice's tunables, read from ``spikes/slice2/data/`` and checked: unknown keys, missing keys and non-finite or
non-positive numbers are refused by name, so a typo in a tuning file is an error, not a silent default."""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from simcore.adapters.loaders import read_yaml
from simcore.core.checks import shown
from slice2_server import WIRE_VERSION, ai
from slice2_server.ai import AiParams, AiValues
from slice2_server.body import BodyParams
from slice2_server.fire import FireParams
from slice2_server.heat_debt import HeatParams
from slice2_server.npc import NpcParams
from slice2_server.rack import RackParams
from slice2_server.room import RoomParams
from slice2_server.tank import TankParams
from slice2_server.voice import VoiceParams

DATA = Path(__file__).resolve().parents[1] / "data"


@dataclass(frozen=True)
class KindleParams:
    reach_m: float


@dataclass(frozen=True)
class StrikeParams:
    reach_m: float
    energy_j: float
    overdrive_energy_j: float
    sigma_m: float
    overdrive_heat_j: float
    recoil_ns: float


@dataclass(frozen=True)
class NpcConfig:
    vendor: NpcParams
    voice: VoiceParams
    canned: Mapping[str, list[str]]  # state -> lines, used when the model can't answer


@dataclass(frozen=True)
class FuelEntry:
    """A flammable material's fire numbers; its density and heat capacity come from the world's material table."""

    releasable_energy_j_kg: float
    ignition_c: float
    burn_rate_kg_s_m2: float


@dataclass(frozen=True)
class FuelConfig:
    materials: Mapping[str, FuelEntry]
    objects: Mapping[str, float]  # named object -> the burnable share of its box
    fire: FireParams


@dataclass(frozen=True)
class RoomConfig:
    room: RoomParams
    rack: RackParams
    tank: TankParams
    outdoor_c: float  # the alley's air: the fire's ambient, so the plume and the skins agree on it


@dataclass(frozen=True)
class AiConfig:
    """The AI's value table, its mind's tunables, its inputs with what carries each (S2-3), and its voice."""

    values: AiValues
    mind: AiParams
    inputs: Mapping[str, str]  # input -> what carries it: an oracle or a named component
    voice: VoiceParams  # the vendor's model and host, with the AI's own persona and length
    canned: Mapping[str, list[str]]  # state -> lines, as the vendor's


@dataclass(frozen=True)
class SliceConfig:
    body: BodyParams
    kindle: KindleParams
    heat: HeatParams
    strike: StrikeParams
    fuel: FuelConfig
    npc: NpcConfig
    room: RoomConfig
    ai: AiConfig


# Each number's bounds, by field name, inclusive: a guard on authored data (a typo, or a hostile log's data), not a
# physics bar. Slice 2's build review (delta 4, trust SF2) found 72 values a positive-number check took that crashed
# replay or a live session (a radiant fraction of 3 made a fire's power negative at its first kindle; a sense radius
# under a cell found no air; extremes overflowed). Each range is the quantity's plausible span in this alley, wide of
# the shipped value; the world's own checks (the stall in open air, the action limits, no tunnelling) still apply
# when it is built. tests/test_*config.py holds every field to a range and every shipped value inside its own.
_FRACTION = (1e-6, 1.0)  # shares, efficiencies and factors
_BURNOUT = (1e-6, 0.5)  # at 1 a fire burns out on its first tick, before it was lit (delta 5, trust SF1)
_ALLEY_M = (1e-3, 12.0)  # a length or a place inside the 12 m by 4 m by 4.8 m alley (alley.EXTENT_M)
BOUNDS: dict[str, tuple[float, float]] = {
    # the body
    "mass_kg": (1.0, 1000.0), "radius_m": (0.05, 1.0), "height_m": (0.2, 3.0), "step_clearance_m": (1e-3, 0.5),
    "walk_speed_m_s": (0.01, 20.0), "overdrive_speed_m_s": (0.01, 20.0), "max_speed_m_s": (0.01, 20.0),
    "response_s": (0.01, 10.0), "reach_m": (0.1, 5.0),
    # substeps a tick: eight times the shipped 8 at most, a ceiling on one tick's work (1e15 hung a replay)
    "substeps": (1.0, 64.0),
    # its heat: capacities and conductances span a hand-held part to a room's air and contents
    "capacity_j_k": (1.0, 1e9), "start_c": (1e-3, 1000.0), "overdrive_w": (1e-3, 1e5), "h_a_w_k": (1e-3, 1e4),
    "radiant_area_m2": (1e-3, 10.0), "coolant_kg": (1e-4, 10.0), "coolant_refill_kg_s": (1e-9, 1.0),
    "puddle_refill_kg_s": (1e-9, 1.0), "boil_c": (1e-3, 1000.0), "evap_max_kg_s": (1e-9, 1.0),
    "latent_j_kg": (1e5, 1e7), "warn_c": (1e-3, 1000.0), "trip_c": (1e-3, 1000.0), "trip_s": (0.1, 3600.0),
    "tripped_speed_factor": _FRACTION,
    # a sensor's sphere holds air only if it is at least the 0.2 m cell's size (``Sim`` refuses "no air within")
    "sense_radius_m": (0.2, 5.0),
    # the strike: its energies within the action limits' 1e9 J
    "energy_j": (1e-3, 1e9), "overdrive_energy_j": (1e-3, 1e9), "sigma_m": (0.01, 5.0), "overdrive_heat_j": (1e-3, 1e7),
    "recoil_ns": (1e-3, 1e5),
    # fuel and fire: a material's energy and burn rate span the solid fuels in the fire data
    "releasable_energy_j_kg": (1e5, 1e8), "ignition_c": (1.0, 1000.0), "burn_rate_kg_s_m2": (1e-6, 1.0),
    "radiant_fraction": _FRACTION, "growth_s": (1.0, 3600.0), "source_radius_m": (0.01, 5.0),
    "burnout_fraction": _BURNOUT, "skin_depth_m": (1e-4, 0.1), "skin_h_w_m2k": (0.1, 1000.0),
    "emissivity": _FRACTION,
    # the vendor
    "stall_x": _ALLEY_M, "stall_y": _ALLEY_M, "safe_x": _ALLEY_M, "safe_y": _ALLEY_M, "effort": _FRACTION,
    "safe_end_x": _ALLEY_M, "safe_end_y": _ALLEY_M, "flee_exit_flux_w_m2": (1.0, 1e6), "danger_m": (1e-3, 5.0),
    "warn_hold_range_m": (1e-3, 50.0), "danger_steps": (1.0, 1000.0),
    "flee_flux_w_m2": (1.0, 1e6), "douse_range_m": _ALLEY_M, "douse_reach_m": _ALLEY_M, "small_fire_w": (1.0, 1e7),
    "charges": (1.0, 100.0), "warn_range_m": (1e-3, 50.0), "comment_range_m": (1e-3, 50.0),
    "timeout_s": (0.1, 60.0), "max_words": (1.0, 500.0),
    # the room and the rack
    "fan_flow_kg_s": (1e-3, 100.0), "heat_w": (1e-3, 1e6),
    # the tank: a few litres to a cistern; water as it comes from a tank indoors
    "water_kg": (0.1, 1000.0), "water_c": (1.0, 60.0), "wet_trip_s": (0.1, 3600.0),
    # the AI: value weights and scores are in units of the rack's worth, 1
    "rack": (1e-6, 10.0), "stall": (1e-6, 10.0), "exposure": (1e-6, 10.0), "heed": (1e-6, 10.0),
    "water": (1e-6, 10.0),
    "act_threshold": (1e-6, 10.0), "cooldown_s": (0.1, 600.0), "act_heat_j": (1e-3, 1e7), "talk_heat_j": (1e-3, 1e7),
    "fan_band_k": (0.1, 500.0), "safe_c": (1e-3, 1000.0), "wet_cost": _FRACTION, "request_s": (0.1, 600.0),
    "reply_gap_s": (0.1, 600.0),
    "hear_range_m": _ALLEY_M, "camera_x": _ALLEY_M, "camera_y": _ALLEY_M, "camera_z": _ALLEY_M,
}  # fmt: skip


def _bounded(value: float, where: str) -> float:
    low, high = BOUNDS[where.rsplit(".", 1)[-1]]
    if not low <= value <= high:
        raise ValueError(f"{where}: must be between {low:g} and {high:g}, got {shown(value)}")
    return value


def _positive(value: object, where: str) -> float:
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise ValueError(f"{where}: must be a finite positive number, got {shown(value)}")
    try:
        number = float(value)
    except OverflowError as e:  # an integer past a float's range
        raise ValueError(f"{where}: must be a finite positive number, got {shown(value)}") from e
    if not math.isfinite(number) or number <= 0:
        raise ValueError(f"{where}: must be a finite positive number, got {shown(value)}")
    return number


def _mapping(value: object, where: str) -> Mapping[str, object]:
    if not isinstance(value, Mapping):
        raise ValueError(f"{where}: must be a mapping")
    return value


def _section(raw: Mapping[str, object], name: str, keys: tuple[str, ...]) -> dict[str, float]:
    section = _mapping(raw.get(name), name)
    if set(section) != set(keys):
        missing, extra = sorted(set(keys) - set(section)), sorted(set(section) - set(keys))
        raise ValueError(f"{name}: missing {missing}, unknown {extra}")
    return {key: _bounded(_positive(section[key], f"{name}.{key}"), f"{name}.{key}") for key in keys}


def _top(raw: object, keys: set[str], what: str) -> Mapping[str, object]:
    top = _mapping(raw, f"the {what} file")
    if top.get("version") != WIRE_VERSION:
        raise ValueError(f"version must be {WIRE_VERSION!r}, got {top.get('version')!r}")
    if set(top) != keys:
        raise ValueError(f"top-level keys must be {sorted(keys)}, got {sorted(top)}")
    return top


def _fields(cls: type) -> tuple[str, ...]:
    return tuple(cls.__dataclass_fields__)  # type: ignore[attr-defined]


def parse_body(raw: object) -> tuple[BodyParams, KindleParams, HeatParams, StrikeParams]:
    top = _top(raw, {"version", "body", "kindle", "heat", "strike"}, "body")
    body = _section(top, "body", _fields(BodyParams))
    if not body["substeps"].is_integer():
        raise ValueError(f"body.substeps: must be a whole number, got {shown(body['substeps'])}")
    substeps = int(body.pop("substeps"))
    kindle = _section(top, "kindle", _fields(KindleParams))
    heat = _section(top, "heat", _fields(HeatParams))
    if not heat["warn_c"] < heat["trip_c"]:
        raise ValueError("heat: warn_c must be below trip_c")
    strike = StrikeParams(**_section(top, "strike", _fields(StrikeParams)))
    return BodyParams(**body, substeps=substeps), KindleParams(**kindle), HeatParams(**heat), strike


def parse_fuel(raw: object, *, ambient_c: float) -> FuelConfig:
    top = _top(raw, {"version", "materials", "objects", "fire"}, "fuel")
    entries = _mapping(top["materials"], "materials")
    materials = {name: FuelEntry(**_section(entries, str(name), _fields(FuelEntry))) for name in entries}
    objects = {str(name): _positive(v, f"objects.{name}") for name, v in _mapping(top["objects"], "objects").items()}
    for name, fraction in objects.items():
        if fraction > 1:
            raise ValueError(f"objects.{name}: a burnable share is at most 1, got {fraction}")
    fire = _section(top, "fire", tuple(k for k in _fields(FireParams) if k != "ambient_c"))
    return FuelConfig(materials, objects, FireParams(**fire, ambient_c=ambient_c))


NPC_STATES = ("flee", "douse", "doused", "warn", "comment", "idle")
# The states each speaker's lines carry, for the log reader; a line names no speaker in slice 1, so it is the
# vendor's. Slice 2 adds the AI.
LINE_STATES: dict[str, tuple[str, ...]] = {"vendor": NPC_STATES, "ai": ai.STATES}


def _text(value: object, where: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{where}: must be non-empty text")
    return value


def parse_npc(raw: object) -> NpcConfig:
    top = _top(raw, {"version", "vendor", "voice", "canned"}, "npc")
    vendor = _section(top, "vendor", _fields(NpcParams))
    if not vendor["charges"].is_integer():
        raise ValueError(f"vendor.charges: must be a whole number, got {vendor['charges']!r}")
    charges = int(vendor.pop("charges"))
    if not vendor["danger_steps"].is_integer():
        raise ValueError(f"vendor.danger_steps: must be a whole number, got {vendor['danger_steps']!r}")
    _check_hysteresis(vendor)
    voice = _mapping(top["voice"], "voice")
    if set(voice) != set(_fields(VoiceParams)):
        raise ValueError(f"voice: keys must be {sorted(_fields(VoiceParams))}, got {sorted(voice)}")
    max_words = _bounded(_positive(voice["max_words"], "voice.max_words"), "voice.max_words")
    if not max_words.is_integer():
        raise ValueError(f"voice.max_words: must be a whole number, got {max_words!r}")
    params = VoiceParams(
        _text(voice["model"], "voice.model"), _text(voice["host"], "voice.host"),
        _bounded(_positive(voice["timeout_s"], "voice.timeout_s"), "voice.timeout_s"), int(max_words),
        _text(voice["persona"], "voice.persona"),
    )  # fmt: skip
    return NpcConfig(NpcParams(**vendor, charges=charges), params, _lines(top["canned"], NPC_STATES, "canned"))


def _check_hysteresis(vendor: Mapping[str, float]) -> None:
    """Each state's way out is looser than its way in, or the vendor would flip between states every tick."""
    if not vendor["flee_exit_flux_w_m2"] < vendor["flee_flux_w_m2"]:
        raise ValueError("vendor: flee_exit_flux_w_m2 must be under flee_flux_w_m2")
    if not vendor["warn_hold_range_m"] > vendor["warn_range_m"]:
        raise ValueError("vendor: warn_hold_range_m must be over warn_range_m")


def parse_room(raw: object, *, outdoor_c: float) -> RoomConfig:
    top = _top(raw, {"version", "room", "rack", "tank"}, "room")
    room = RoomParams(**_section(top, "room", _fields(RoomParams)))
    rack = RackParams(**_section(top, "rack", _fields(RackParams)))
    if rack.start_c >= rack.trip_c:
        raise ValueError(f"rack.start_c {rack.start_c} must be under rack.trip_c {rack.trip_c}: it would open tripped")
    tank = TankParams(**_section(top, "tank", _fields(TankParams)))
    return RoomConfig(room, rack, tank, outdoor_c)


def _lines(raw: Mapping[str, object], states: tuple[str, ...], where: str) -> dict[str, list[str]]:
    canned = _mapping(raw, where)
    if set(canned) != set(states):
        raise ValueError(f"{where}: needs lines for exactly {sorted(states)}, got {sorted(canned)}")
    lines = {}
    for state in states:
        listed = canned[state]
        if not isinstance(listed, list) or not listed:
            raise ValueError(f"{where}.{state}: must be a non-empty list of lines")
        lines[state] = [_text(line, f"{where}.{state}") for line in listed]
    return lines


def parse_ai(raw: object, *, voice: VoiceParams) -> AiConfig:
    """The AI's file. Its inputs must name exactly what ``ai.Perception`` reads, each with what carries it."""
    top = _top(raw, {"version", "values", "mind", "inputs", "voice", "canned"}, "ai")
    values = AiValues(**_section(top, "values", _fields(AiValues)))
    mind = AiParams(**_section(top, "mind", _fields(AiParams)))
    inputs = _mapping(top["inputs"], "inputs")
    if set(inputs) != set(ai.INPUTS):  # as a set: a session log keeps the data with its keys sorted
        raise ValueError(f"inputs: must list exactly {list(ai.INPUTS)}, got {shown(sorted(inputs))}")
    carried = {name: _text(inputs[name], f"inputs.{name}") for name in ai.INPUTS}
    own = _mapping(top["voice"], "voice")
    if set(own) != {"persona", "max_words"}:
        raise ValueError(f"voice: keys must be ['max_words', 'persona'], got {sorted(own)}")
    max_words = _bounded(_positive(own["max_words"], "voice.max_words"), "voice.max_words")
    if not max_words.is_integer():
        raise ValueError(f"voice.max_words: must be a whole number, got {max_words!r}")
    persona = _text(own["persona"], "voice.persona")
    params = VoiceParams(voice.model, voice.host, voice.timeout_s, int(max_words), persona)
    return AiConfig(values, mind, carried, params, _lines(top["canned"], ai.STATES, "canned"))


FILES = ("body", "fuel", "npc", "room", "ai")


def raw(data: Path = DATA) -> dict[str, object]:
    """The data files as read, before parsing: what a session log keeps, so a replay runs on the tuning it was played
    on. The repo's strict YAML reader: a repeated key is refused, not silently overridden by the last one."""
    return {name: read_yaml(data / f"{name}.yaml") for name in FILES}


def parse(files: object, *, ambient_c: float = 20.0) -> SliceConfig:
    """``raw``'s mapping, parsed and checked: every file by its parser, each refusal naming what is wrong."""
    if not isinstance(files, dict) or set(files) != set(FILES):
        raise ValueError(f"the slice's data is the files {list(FILES)}, got {shown(files)}")
    body, kindle, heat, strike = parse_body(files["body"])
    fuel = parse_fuel(files["fuel"], ambient_c=ambient_c)
    room = parse_room(files["room"], outdoor_c=ambient_c)
    npc = parse_npc(files["npc"])
    if missing := [name for name in ai.FUELS if name not in fuel.objects]:
        raise ValueError(f"fuel: objects {missing} are named by the AI (ai.FUELS) but not in fuel.yaml")
    return SliceConfig(body, kindle, heat, strike, fuel, npc, room, parse_ai(files["ai"], voice=npc.voice))


def load(data: Path = DATA, *, ambient_c: float = 20.0) -> SliceConfig:
    return parse(raw(data), ambient_c=ambient_c)
