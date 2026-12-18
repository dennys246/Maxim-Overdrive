import dataclasses
import math

from slice2_server import config, nav
from slice2_server.body import Body, Cells
from slice2_server.npc import Perception, SeenFire, Way, _go, _rect, _refuge, decide
from slice2_server.sim import Sim

C = config.load()
P = C.npc.vendor
CRATE = SeenFire("crate", (6.3, 2.9, 0.7), ((6.0, 2.6, 0.4), (6.6, 3.2, 1.0)), 20e3)  # just lit, growing
FAR = SeenFire("crate_far", (9.3, 1.1, 0.7), ((9.0, 0.8, 0.4), (9.6, 1.4, 1.0)), 20e3)
DUMPSTER = SeenFire("dumpster", (3.0, 2.3, 0.7), ((2.6, 2.0, 0.4), (3.4, 2.6, 1.0)), 300e3)  # grown


def _nav() -> nav.Nav:
    sim = Sim(C)
    cells = Cells(sim.frame.solid, sim.frame.dx_m)
    return nav.Nav(cells, sim.vendor.feet_z, C.body)


NAV = _nav()


def _seen(**kw) -> Perception:
    base = {"flux_w_m2": 0.0, "fires": (), "player_x": 1.0, "player_y": 2.0, "player_core_c": 37.0,
            "player_warn_c": 70.0, "charges": 1, "state": "idle"}  # fmt: skip
    return Perception(**(base | kw))


def _stall() -> Body:
    return Body(P.stall_x, P.stall_y, 0.4)


def test_flee_beats_everything_and_heads_for_the_refuge_farther_from_the_fire() -> None:
    from_crate = decide(_stall(), _seen(flux_w_m2=P.flee_flux_w_m2 + 1, fires=(CRATE,)), P, NAV)
    assert from_crate.state == "flee"
    assert from_crate.command.dir_x < 0, "west, toward the alley's mouth: the crate is nearer its far end"
    from_dumpster = decide(_stall(), _seen(flux_w_m2=P.flee_flux_w_m2 + 1, fires=(DUMPSTER,)), P, NAV)
    assert from_dumpster.state == "flee"
    # Its first step east says little (the way to the mouth starts round the stall too), so ask where it is going.
    assert _refuge((DUMPSTER,), P) == (P.safe_end_x, P.safe_end_y), "the far end: the dumpster is by the mouth"
    assert _refuge((CRATE,), P) == (P.safe_x, P.safe_y)
    assert _refuge((), P) == (P.safe_x, P.safe_y), "the mouth on a tie"


def test_fleeing_lasts_until_the_flux_falls_under_the_exit_threshold() -> None:
    # Hysteresis (O199): between the two thresholds the vendor keeps doing what it was doing.
    between = (P.flee_exit_flux_w_m2 + P.flee_flux_w_m2) / 2
    assert decide(_stall(), _seen(flux_w_m2=between, fires=(FAR,), state="flee"), P, NAV).state == "flee"
    assert decide(_stall(), _seen(flux_w_m2=between, fires=(FAR,), state="warn"), P, NAV).state == "warn"
    below = P.flee_exit_flux_w_m2 - 1
    assert decide(_stall(), _seen(flux_w_m2=below, fires=(FAR,), state="flee"), P, NAV).state == "warn"


def test_a_watch_once_begun_holds_out_to_the_hold_range() -> None:
    at = Body(1.0, 2.0, 0.4)  # at the mouth: the far crate is 8.4 m off, past warn_range_m and inside the hold
    assert P.warn_range_m < math.dist((at.x, at.y), FAR.centroid[:2]) <= P.warn_hold_range_m
    for state, now in (("idle", "idle"), ("warn", "warn"), ("flee", "warn")):
        assert decide(at, _seen(fires=(FAR,), charges=0, state=state), P, NAV).state == now, state


def test_a_small_fire_near_the_stall_is_walked_to_then_doused() -> None:
    walking = decide(_stall(), _seen(fires=(CRATE,)), P, NAV)
    assert walking.state == "douse"
    assert walking.douse is None
    assert walking.command.dir_x > 0
    close = Body(5.2, 2.9, 0.4)  # 0.8 m from the crate's face
    assert decide(close, _seen(fires=(CRATE,)), P, NAV).douse == "crate"


def test_the_fire_it_walks_to_douse_does_not_push_its_route_off() -> None:
    # Fix pass review EX3: leaving the fire being doused in the danger set changed 146 squares' steps and no test saw.
    me, crate = Body(4.1, 1.1, 0.4), _rect(CRATE.bounds)
    goal = nav.Goal(rect=crate, within_m=P.douse_reach_m)
    clear = _go(me, goal, Way(NAV, nav.Danger((), P.danger_m, int(P.danger_steps))), P.effort, arrive_m=0.0)
    kept_off = _go(me, goal, Way(NAV, nav.Danger((crate,), P.danger_m, int(P.danger_steps))), P.effort, arrive_m=0.0)
    assert clear != kept_off, "a precondition: from here the crate's own band would change the step"
    assert decide(me, _seen(fires=(CRATE,)), P, NAV).command == clear


def test_with_no_charge_or_a_big_fire_it_warns_instead() -> None:
    assert decide(_stall(), _seen(fires=(CRATE,), charges=0), P, NAV).state == "warn"
    big = SeenFire("crate", CRATE.centroid, CRATE.bounds, P.small_fire_w + 1.0)
    assert decide(_stall(), _seen(fires=(big,)), P, NAV).state == "warn"


def test_a_fire_far_from_the_stall_is_warned_about_not_doused() -> None:
    d = decide(_stall(), _seen(fires=(FAR,)), P, NAV)
    assert d.state == "warn"
    assert d.target == "crate_far"


def test_it_comments_on_an_overheating_player_close_by() -> None:
    hot = {"player_core_c": 75.0, "player_x": P.stall_x - 1.0, "player_y": P.stall_y}
    assert decide(_stall(), _seen(**hot), P, NAV).state == "comment"
    far = hot | {"player_x": P.stall_x - P.comment_range_m - 1.0}
    assert decide(_stall(), _seen(**far), P, NAV).state == "idle"


def test_idle_walks_back_to_the_stall_and_stops_there() -> None:
    away = decide(Body(P.stall_x + 2.0, P.stall_y, 0.4), _seen(), P, NAV)
    assert away.state == "idle"
    assert away.command.dir_x < 0
    assert away.command.effort == P.effort
    assert decide(_stall(), _seen(), P, NAV).command.effort == 0.0


def test_the_danger_bands_cost_is_read_from_the_npc_file() -> None:
    # Fix pass delta (Executor): the pins hold the shipped danger_steps, not where it comes from; a hard-coded 6 stayed
    # green, so a session 2 tuning of it would be logged and do nothing. Fleeing the dumpster from (1.9, 1.9), the
    # band's cost decides the first step.
    me, seen = Body(1.9, 1.9, 0.4), _seen(flux_w_m2=P.flee_flux_w_m2 + 1, fires=(DUMPSTER,))
    cheap, dear = (dataclasses.replace(P, danger_steps=s) for s in (1.0, 40.0))
    assert decide(me, seen, cheap, NAV).command != decide(me, seen, dear, NAV).command
