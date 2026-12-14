"""A playtest session's numbers, for the verdict note (plan §7; the playtest kit's "Numbers from each session").

Two sources, so nothing is stored twice:

- **Replayed:** the log keeps every intent and the simulation is deterministic, so a replay reproduces the session
  tick by tick. An ``Observer`` watches it: Overdrive seconds, trips, time in the puddle, fires lit and spread, the
  vendor's states, strikes, the room's air, the fan's intake and the rack at their
  hottest, the rack's trips.
- **Read from the log:** what the server recorded beside the intents: the vendor's lines (source, latency, queue
  time) and the tick stats (CPU, overruns).

The replay is trusted only if it ends on the digest the server recorded; ``replay_matches`` says whether it did, and
the report says it loudly when it didn't (a replay that diverged describes some other session).
"""

from __future__ import annotations

import json
import statistics
from collections.abc import Sequence
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path

from simcore.core.checks import shown
from slice2_server import LOG_VERSION, RULES_VERSION, alley, config
from slice2_server.intents import Intent, Say, parse
from slice2_server.sim import ENGINE, Sim

TICK_S = 0.1
SPACINGS_M = (0.2, 0.1)  # the grids a session runs on: the verification ladder's two coarse ones


@dataclass
class Observer:
    """Counts what happens as a replay runs, one tick at a time."""

    ticks: int = 0
    overdrive_ticks: int = 0
    tripped_ticks: int = 0
    trips: int = 0
    puddle_ticks: int = 0
    puddle_entries: list[float] = field(default_factory=list)  # coolant fraction on each entry
    kindles_ok: int = 0
    kindles_refused: int = 0
    spreads: int = 0
    burnouts: int = 0
    douses: int = 0
    vendor_states: dict[str, int] = field(default_factory=dict)  # state -> times entered
    strikes: int = 0
    overdrive_strikes: int = 0
    room_max_c: float | None = None  # the room's air at its hottest, of the ticks watched
    intake_max_c: float | None = None  # the fan's intake air at its hottest
    fan_ticks: int = 0  # ticks the fan ran (switched on: a trip leaves it as it was)
    rack_max_c: float | None = None
    rack_trips: int = 0
    _rack_was_tripped: bool = False
    _was_tripped: bool = False
    _was_in_puddle: bool = False

    def before(self, sim: Sim) -> None:
        """Read the state the tick starts from: entries into the puddle and trips are judged on it."""
        in_puddle = alley.in_puddle(sim.body.x, sim.body.y)
        if in_puddle and not self._was_in_puddle:
            self.puddle_entries.append(sim.heat.coolant_kg / sim.config.heat.coolant_kg)
        self._was_in_puddle = in_puddle

    def after(self, sim: Sim, events: Sequence[dict[str, object]]) -> None:
        self.ticks += 1
        self.overdrive_ticks += sim.overdrive_on()
        self.tripped_ticks += sim.heat.tripped
        if sim.heat.tripped and not self._was_tripped:
            self.trips += 1
        self._was_tripped = sim.heat.tripped
        self.puddle_ticks += alley.in_puddle(sim.body.x, sim.body.y)
        self.room_max_c = max(sim.room_c, self.room_max_c if self.room_max_c is not None else sim.room_c)
        intake = sim.intake_c()
        self.intake_max_c = max(intake, self.intake_max_c if self.intake_max_c is not None else intake)
        self.fan_ticks += sim.fan_on
        self.rack_max_c = max(sim.rack.core_c, self.rack_max_c if self.rack_max_c is not None else sim.rack.core_c)
        self.rack_trips += sim.rack.tripped and not self._rack_was_tripped
        self._rack_was_tripped = sim.rack.tripped
        for event in events:
            self._count(event)

    def _count(self, event: dict[str, object]) -> None:
        what = event["what"]
        if what == "kindle":
            if event["ok"]:
                self.kindles_ok += 1
            else:
                self.kindles_refused += 1
        elif what == "ignited":
            self.spreads += 1
        elif what == "burnt_out":
            self.burnouts += 1
        elif what == "doused":
            self.douses += 1
        elif what == "npc":
            state = str(event["state"])
            self.vendor_states[state] = self.vendor_states.get(state, 0) + 1
        elif what == "strike" and event["ok"]:
            self.strikes += 1
            self.overdrive_strikes += bool(event["overdrive"])


def observe(
    ticks: Sequence[Sequence[Intent]],
    *,
    cfg: config.SliceConfig | None = None,
    dx_m: float = 0.2,
    counted: range | None = None,
) -> tuple[Observer, Sim]:
    """Replay ``ticks`` (one sequence of intents per tick) on ``cfg`` (the shipped data by default) and watch the
    ticks in ``counted`` (all of them by default): the replay runs every tick, the numbers cover the player's."""
    sim, seen = Sim(cfg or config.load(), dx_m=dx_m), Observer()
    for t, intents in enumerate(ticks):
        watched = counted is None or t in counted
        if watched:
            seen.before(sim)
        events = sim.step(list(intents))
        if watched:
            seen.after(sim, events)
    return seen, sim


class LogRefused(ValueError):
    """A session log this slice can't replay: another layout or engine cadence, data that doesn't parse, or a file
    that isn't a whole log (a server killed mid-write). The message says which."""


def log_meta(dx_m: float, *, data: dict[str, object]) -> dict[str, object]:
    """The log's first record: its layout version, the grid, the engine's cadence and the data files (``config.raw``)
    it was played on, so a replay after a retune still runs the tuning the session had."""
    engine = {"tick_us": ENGINE.tick_us, "physics_every": ENGINE.physics_every}
    return {
        "meta": {
            "log": LOG_VERSION,
            "rules": RULES_VERSION,
            "dx_m": dx_m,
            "tick_s": ENGINE.tick_us / 1e6,
            "engine": engine,
            "data": data,
        }
    }


def _check_meta(path: Path, records: list[dict[str, object]]) -> dict[str, object]:
    meta = records[0].get("meta") if records and isinstance(records[0], dict) else None
    if not isinstance(meta, dict):
        raise LogRefused(f"{path.name} doesn't start with a meta record")
    version = meta.get("log")
    if version != LOG_VERSION:
        raise LogRefused(
            f"{path.name} is a {version or 'pre-version'} log; this slice reads {LOG_VERSION} only (a log replays only"
            " on the engine it was recorded on)"
        )
    if meta.get("engine") != log_meta(0.0, data={})["meta"]["engine"]:  # type: ignore[index]
        raise LogRefused(f"{path.name} was recorded at engine cadence {meta.get('engine')}, this slice runs another")
    return meta


@dataclass(frozen=True)
class LogParts:
    cfg: config.SliceConfig  # the data the session was played on
    dx_m: float
    ticks: list[list[Intent]]
    digest: str | None  # the clean end's, or None
    crashed: bool
    lines: list[dict[str, object]]
    stats: list[dict[str, float]]
    rules: str | None = None  # the rules the session was recorded under, if the log says (from 2026-12-03)
    joined: int | None = None  # the tick the player's hello came, if the log says (logs before 2026-12-03 don't)
    left: int | None = None  # the tick the player's client left, if it did before the end


def _records(path: Path) -> list[dict[str, object]]:
    records = []
    for number, line in enumerate(path.read_text().splitlines(), 1):
        try:
            record = json.loads(line)
        except json.JSONDecodeError as exc:
            why = f"{path.name} line {number} isn't a whole record ({exc.msg}); was the server killed mid-write?"
            raise LogRefused(why) from exc
        except (ValueError, RecursionError) as exc:  # an integer past Python's digit limit; nesting past the stack
            raise LogRefused(f"{path.name} line {number} can't be read: {type(exc).__name__}") from exc
        if not isinstance(record, dict):
            raise LogRefused(f"{path.name} line {number} isn't a record")
        records.append(record)
    return records


def _spacing(value: object) -> float:
    """The log's grid spacing, refused unless it is one the slice runs on (``serve``'s choices); slice 2's build
    review (delta, trust SF3) found 10**400, nan, 0, a negative or a bool crashed replay past the refusal."""
    if not isinstance(value, float) or value not in SPACINGS_M:
        raise ValueError(f"dx_m must be one of {SPACINGS_M}, got {shown(value)}")
    return value


def read_log(path: Path) -> LogParts:
    records = _records(path)
    meta = _check_meta(path, records)
    try:
        cfg, dx_m = config.parse(meta.get("data")), _spacing(meta["dx_m"])
        rules = meta.get("rules")
        return replace(_parts(cfg, dx_m, records[1:]), rules=None if rules is None else str(rules))
    except (ValueError, KeyError, TypeError) as exc:  # LogRefused and the wire's refusals are ValueErrors too
        raise LogRefused(f"{path.name} can't be replayed: {type(exc).__name__}: {exc}") from exc


def _parts(cfg: config.SliceConfig, dx_m: float, records: list[dict[str, object]]) -> LogParts:
    by_tick: dict[int, list[Intent]] = {}
    end = crashed = joined = left = None
    lines, stats = [], []
    for r in records:
        if r.get("client") == "joined" and joined is None:
            joined = int(r["tick"])
        if r.get("client") == "left":
            left = int(r["tick"])
        if "intents" in r:
            by_tick[int(r["tick"])] = [parse(raw) for raw in r["intents"]]
        lines += [r["line"]] if "line" in r else []
        stats += [r["stats"]] if "stats" in r else []
        end = r.get("end", end)
        crashed = r.get("crashed", crashed)
    if end is not None:
        last = int(end["tick"])
    else:
        last = (int(crashed["tick"]) if crashed is not None else max(by_tick, default=-1)) + 1
    ticks = [by_tick.get(t, []) for t in range(last)]
    digest = None if end is None else str(end["digest"])
    return LogParts(cfg, dx_m, ticks, digest, crashed is not None, lines, stats, joined=joined, left=left)


def _p95(values: list[float]) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    return ordered[max(0, round(0.95 * len(ordered)) - 1)]


def line_numbers(lines: list[dict[str, object]]) -> dict[str, object]:
    latency = [float(line["latency_s"]) for line in lines]  # type: ignore[arg-type]
    queued = [float(line.get("queued_s", 0.0)) for line in lines]  # type: ignore[arg-type]
    canned = [line for line in lines if line["source"] == "canned"]
    return {
        "lines": len(lines),
        "from_model": len(lines) - len(canned),
        "canned": len(canned),
        "replies": sum(1 for line in lines if line.get("reply") is True),  # answers to the player's words
        "canned_reasons": sorted({str(line["why_canned"]) for line in canned}),
        "latency_p95_s": _p95(latency),
        "latency_median_s": statistics.median(latency) if latency else None,
        "queued_p95_s": _p95(queued),
    }


def stat_numbers(stats: list[dict[str, float]]) -> dict[str, object]:
    if not stats:
        return {"windows": 0}
    ticks = sum(s["ticks"] for s in stats)
    return {
        "windows": len(stats),
        "overruns": sum(s["overruns"] for s in stats),
        "overruns_per_50_ticks": sum(s["overruns"] for s in stats) / ticks * 50,
        "tick_cpu_ms_mean": sum(s["tick_cpu_ms_mean"] * s["ticks"] for s in stats) / ticks,
        "tick_cpu_ms_max": max(s["tick_cpu_ms_max"] for s in stats),
        "state_kb_mean": sum(s["state_kb_mean"] * s["ticks"] for s in stats) / ticks,
    }


def session_metrics(path: Path) -> dict[str, object]:
    """Every number the playtest kit asks of a session, with whether the replay can be trusted."""
    parts = read_log(path)
    # A cut-off log's ticks stop at its last intent, which can be short of the "left" tick: never count past them.
    stop = len(parts.ticks) if parts.left is None else min(parts.left, len(parts.ticks))
    counted = range(min(parts.joined or 0, stop), stop)
    seen, sim = observe(parts.ticks, cfg=parts.cfg, dx_m=parts.dx_m, counted=counted)
    minutes = seen.ticks * TICK_S / 60
    counts = {k: v for k, v in asdict(seen).items() if not k.startswith("_")}
    return {
        "log": str(path),
        "replay_matches": parts.digest is not None and sim.digest() == parts.digest,
        "ended": "crashed" if parts.crashed else ("cleanly" if parts.digest is not None else "cut off"),
        "rules": parts.rules,
        "play_minutes": minutes,
        "player_ticks": [counted.start, counted.stop],  # the ticks counted, of the log's
        "logged_ticks": len(parts.ticks),
        "overdrive_s_per_min": seen.overdrive_ticks * TICK_S / minutes if minutes else 0.0,
        "tripped_s": seen.tripped_ticks * TICK_S,
        "puddle_s": seen.puddle_ticks * TICK_S,
        "replayed": counts,
        "voice": line_numbers(parts.lines),
        "said": sum(isinstance(i, Say) for t in counted for i in parts.ticks[t]),  # player lines, answered or not
        "budget": stat_numbers(parts.stats),
    }


def _why_not(m: dict[str, object]) -> str:
    """Why a replay may not match, in words: other rules first, since a rule change is the usual cause."""
    rules = m.get("rules")
    if m["ended"] != "cleanly":  # no digest to match, whatever the rules
        return {"crashed": "the session crashed", "cut off": "the session was cut off, with no end record"}[
            str(m["ended"])
        ]
    if rules != RULES_VERSION:
        recorded = "rules from before they were logged" if rules is None else str(rules)
        return f"recorded under {recorded}, this code runs {RULES_VERSION}: replay it on the code it was recorded on"
    return "the session ended cleanly on another digest"


def _window(m: dict[str, object]) -> str:
    """Says so when the numbers count only part of the log: the ticks between the player joining and leaving."""
    start, stop = m.get("player_ticks", [0, m.get("logged_ticks")])  # type: ignore[misc]
    if [start, stop] == [0, m.get("logged_ticks")]:
        return ""
    return f" (the player's ticks {start} to {stop}, of {m['logged_ticks']} logged)"


def _c(value: object) -> str:
    return "not watched" if value is None else f"{value:.1f} C"


def report(m: dict[str, object]) -> str:
    """The numbers as a short text block for the verdict note's working."""
    r = m["replayed"]
    v, b = m["voice"], m["budget"]
    if not (isinstance(r, dict) and isinstance(v, dict) and isinstance(b, dict)):
        raise TypeError("report() takes what session_metrics() returns")
    trust = "replay MATCHES the recorded end" if m["replay_matches"] else (
        f"WARNING: replay does NOT match ({_why_not(m)}); the replayed numbers describe some other run"
    )  # fmt: skip
    out = [
        f"{m['log']}: {trust}",
        f"play: {m['play_minutes']:.1f} min{_window(m)}",
        f"Overdrive: {m['overdrive_s_per_min']:.1f} s per minute; trips {r['trips']}, {m['tripped_s']:.0f} s tripped",
        f"puddle: {m['puddle_s']:.0f} s, entered {len(r['puddle_entries'])} times "
        f"(coolant on entry: {', '.join(f'{c:.0%}' for c in r['puddle_entries']) or 'never'})",
        f"fire: {r['kindles_ok']} lit by F ({r['kindles_refused']} refused), {r['spreads']} spread, "
        f"{r['burnouts']} burnt out, {r['douses']} doused",
        f"vendor: {r['vendor_states'] or 'never left idle'}",
        f"strikes: {r['strikes']} ({r['overdrive_strikes']} in Overdrive)",
        f"room: hottest {_c(r['room_max_c'])}, intake hottest {_c(r['intake_max_c'])}, "
        f"fan on {r['fan_ticks'] * TICK_S:.0f} s; rack hottest {_c(r['rack_max_c'])}, tripped {r['rack_trips']} times",
        f"voice: {v['from_model']} model, {v['canned']} canned {v['canned_reasons'] or ''}, "
        f"{v['replies']} answering the player (of {m.get('said', 0)} said); "
        f"latency p95 {v['latency_p95_s']} s, queue p95 {v['queued_p95_s']} s",
        f"budget: {b}",
    ]
    return "\n".join(out)
