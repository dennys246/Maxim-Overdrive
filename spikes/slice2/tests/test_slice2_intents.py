import math

import pytest
from slice2_server.intents import Ask, Kindle, Move, Say, Strike, parse, parse_client
from slice2_server.wire import WireRefused


def test_a_move_is_normalised() -> None:
    intent = parse({"type": "move", "dir": [3, 4], "effort": 0.5, "overdrive": True})
    assert isinstance(intent, Move)
    c = intent.command
    assert (c.dir_x, c.dir_y, c.effort, c.overdrive) == (0.6, 0.8, 0.5, True)
    assert math.hypot(c.dir_x, c.dir_y) == pytest.approx(1.0)


def test_a_zero_direction_stands_still() -> None:
    intent = parse({"type": "move", "dir": [0, 0], "effort": 1, "overdrive": False})
    assert isinstance(intent, Move)
    assert intent.command.effort == 0.0


def test_kindle_strike_and_say_parse() -> None:
    assert parse({"type": "kindle"}) == Kindle()
    assert parse({"type": "strike"}) == Strike()
    assert parse({"type": "say", "text": "  hot noodles?  ", "to": "vendor", "heard": True}) == Say(
        "hot noodles?", "vendor", heard=True
    )


def test_a_client_names_its_listener_and_only_the_log_says_whether_it_heard() -> None:
    # O199: the player chooses who the words are for; whether they reached it is the server's, never the client's.
    said = {"type": "say", "text": "spray it", "to": "ai"}
    assert parse_client(said) == Say("spray it", "ai", heard=None)
    assert parse({**said, "heard": False}) == Say("spray it", "ai", heard=False)
    with pytest.raises(WireRefused, match="keys"):
        parse_client({**said, "heard": True})
    with pytest.raises(WireRefused, match="keys"):
        parse(said)


GOOD = {"type": "move", "dir": [1, 0], "effort": 1, "overdrive": False}


@pytest.mark.parametrize(
    ("raw", "code"),
    [
        ({**GOOD, "extra": 1}, "bad_intent"),
        ({k: v for k, v in GOOD.items() if k != "effort"}, "bad_intent"),
        ({**GOOD, "dir": [1]}, "bad_intent"),
        ({**GOOD, "dir": "east"}, "bad_intent"),
        ({**GOOD, "dir": [1, True]}, "bad_intent"),
        ({**GOOD, "dir": [1, float("inf")]}, "bad_intent"),
        ({**GOOD, "effort": 1.5}, "bad_intent"),
        ({**GOOD, "effort": -0.1}, "bad_intent"),
        ({**GOOD, "effort": "1"}, "bad_intent"),
        ({**GOOD, "overdrive": 1}, "bad_intent"),
        ({"type": "kindle", "at": [1, 2, 3]}, "bad_intent"),
        ({"type": "look", "yaw": 1.0}, "unknown_type"),
        ({"type": "strike", "at": [1, 2, 3]}, "bad_intent"),
        ({"type": "say"}, "bad_intent"),
        ({"type": "say", "text": "   ", "to": "ai", "heard": True}, "bad_intent"),
        ({"type": "say", "text": "x" * 201, "to": "ai", "heard": True}, "bad_intent"),
        ({"type": "say", "text": 42, "to": "ai", "heard": True}, "bad_intent"),
        ({"type": "say", "text": "hi", "to": "crowd", "heard": True}, "bad_intent"),
        ({"type": "say", "text": "hi", "to": None, "heard": True}, "bad_intent"),
        ({"type": "say", "text": "hi", "to": "ai", "heard": 1}, "bad_intent"),
        ({"type": "say", "text": "hi", "to": "ai", "heard": None}, "bad_intent"),
        ({"no": "type"}, "unknown_type"),
    ],
)
def test_every_malformed_intent_is_refused_with_a_code(raw: dict, code: str) -> None:
    with pytest.raises(WireRefused) as caught:
        parse(raw)
    assert caught.value.code == code


def test_a_refusal_echoes_a_clients_keys_bounded() -> None:
    """Slice 2's build review (delta 2 trust NIT1, delta 3 DY3): a key can be anything a client sent, so the refusal
    shows it through ``shown``, never whole."""
    key = "k" * 300
    with pytest.raises(WireRefused) as caught:
        parse({"type": "kindle", key: 1})
    assert key not in str(caught.value)
    assert len(str(caught.value)) < 200


def test_the_log_reads_the_servers_ask_and_a_client_may_not_send_one() -> None:
    raw = {"type": "ask", "act": "spray_stall", "answered": True}
    assert parse(raw) == Ask("spray_stall", answered=True)
    assert parse({**raw, "act": None, "answered": False}) == Ask(None, answered=False)
    with pytest.raises(WireRefused, match="the server's"):
        parse_client(raw)
    assert parse_client({"type": "kindle"}) == Kindle()


@pytest.mark.parametrize(
    ("raw", "said"),
    [
        ({"type": "ask", "act": "spray_moon", "answered": True}, "act must be one of"),
        ({"type": "ask", "act": ["spray_stall"], "answered": True}, "act must be one of"),
        ({"type": "ask", "act": "fan_on", "answered": 1}, "answered must be true or false"),
        ({"type": "ask", "act": "fan_on"}, "keys"),
        ({"type": "ask", "act": "fan_on", "answered": True, "by": "me"}, "keys"),
    ],
)
def test_an_ask_the_server_never_writes_is_refused(raw: dict, said: str) -> None:
    with pytest.raises(WireRefused, match=said):
        parse(raw)
