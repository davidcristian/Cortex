from collections.abc import Mapping
from datetime import UTC, datetime
from zoneinfo import ZoneInfo

import pytest
import swap_harness as harness
from swap_harness import ScriptedBrainBackend

from cortex_core import (
    SCHEDULE_TOOL_NAME,
    DisplayZone,
    InMemorySessionStore,
    InMemoryToolRegistry,
    Message,
    RecordingAuditSink,
    Role,
    TaintLedger,
    ToolCall,
    ToolDispatcher,
    ToolSpec,
    TurnCapabilities,
)
from cortex_core.brain_phase import BrainPhase
from cortex_core.handoff_view import daily_refused_calls
from cortex_core.schedule_daily_unasked import (
    DAILY_UNASKED_MSG,
    daily_refusal,
    daily_unasked,
    next_once,
)
from cortex_core.schedule_midnight import MIDNIGHT_TIME_MSG
from cortex_core.schedule_verbs import EDIT_SCHEDULED_TOOL_NAME
from cortex_core.tool_loop import ToolLoopContext, stream_tool_loop

_DENVER = DisplayZone(name="America/Denver", tz=ZoneInfo("America/Denver"))
# 22:10 on Saturday 2026-11-28 in Denver.
_EVENING = datetime(2026, 11, 29, 5, 10, tzinfo=UTC)
_PILLS = "Remind me at 00:30 to take my pills."
_DAILY = {"kind": "reminder", "text": "take my pills", "at_time": "00:30"}
_ONCE = {"kind": "reminder", "text": "take my pills", "at": "2026-11-29T00:30:00"}


@pytest.mark.parametrize(
    "message",
    [
        _PILLS,
        "Remind me at 23:40 to call my sister.",
        "Rappelle-moi à 1 h 15 de sortir le linge de la machine.",
        "Could you remind me every day at 00:30 to take my pills?",
        "",
    ],
)
def test_a_daily_rule_for_a_message_stating_no_repeat_is_unasked(message: str) -> None:
    assert daily_unasked(ToolCall(id="c", name=SCHEDULE_TOOL_NAME, arguments=_DAILY), message)


@pytest.mark.parametrize(
    "message",
    [
        "Remind me every day at 00:30 to take my pills.",
        "Rappelle-moi tous les jours à 00:30 de prendre mes cachets.",
        "Erinnere mich jeden Abend um 22 Uhr an die Tabletten.",
        "Set a daily reminder at 7 to stretch.",
        "Remind me at 7 every morning to stretch.",
    ],
)
def test_a_daily_rule_for_a_message_stating_a_repeat_is_asked(message: str) -> None:
    assert not daily_unasked(ToolCall(id="c", name=SCHEDULE_TOOL_NAME, arguments=_DAILY), message)


@pytest.mark.parametrize(
    ("name", "arguments"),
    [
        (SCHEDULE_TOOL_NAME, {**_DAILY, "on_days": ["mon"]}),
        (SCHEDULE_TOOL_NAME, {**_DAILY, "on_month_days": [1]}),
        (SCHEDULE_TOOL_NAME, {**_DAILY, "on_dates": ["12-24"]}),
        (SCHEDULE_TOOL_NAME, _ONCE),
        (SCHEDULE_TOOL_NAME, {"text": "x", "in_seconds": 600}),
        (EDIT_SCHEDULED_TOOL_NAME, {"id": "i", "at_time": "00:30"}),
        ("set_volume", {"at_time": "00:30"}),
    ],
)
def test_a_call_with_a_day_selector_no_at_time_or_another_name_is_not_a_daily_rule(
    name: str, arguments: Mapping[str, object]
) -> None:
    assert not daily_unasked(ToolCall(id="c", name=name, arguments=arguments), _PILLS)


@pytest.mark.parametrize(
    ("refused_at", "at_time", "expected"),
    [
        ("00:30", "00:30", False),
        ("00:30", "09:00", True),
        ("00:30", "half past", True),
        ("half past", "half past", False),
    ],
)
def test_a_daily_rule_is_unasked_only_at_a_time_no_refused_call_names(
    refused_at: str, at_time: str, *, expected: bool
) -> None:
    refused = (
        ToolCall(id="c0", name=SCHEDULE_TOOL_NAME, arguments={**_DAILY, "at_time": refused_at}),
    )
    call = ToolCall(id="c", name=SCHEDULE_TOOL_NAME, arguments={**_DAILY, "at_time": at_time})
    assert daily_unasked(call, _PILLS, refused) is expected


@pytest.mark.parametrize(
    ("at_time", "now", "expected"),
    [
        ("00:30", _EVENING, "2026-11-29T00:30:00"),
        ("23:40", _EVENING, "2026-11-28T23:40:00"),
        ("22:10", _EVENING, "2026-11-29T22:10:00"),
        ("22:00", _EVENING, "2026-11-29T22:00:00"),
        # 01:45 in daylight time; the clock reads 01:30 a second time at 08:30 UTC.
        ("01:30", datetime(2026, 11, 1, 7, 45, tzinfo=UTC), "2026-11-01T01:30:00"),
    ],
)
def test_the_next_once_is_the_first_wall_time_still_ahead(
    at_time: str, now: datetime, expected: str
) -> None:
    once = next_once(at_time, now, _DENVER)
    assert once is not None
    assert once.isoformat() == expected


@pytest.mark.parametrize("at_time", ["25:00", "00:30:15", None, 30])
def test_an_unreadable_at_time_has_no_next_once(at_time: object) -> None:
    assert next_once(at_time, _EVENING, _DENVER) is None


def test_the_refusal_names_the_next_date_time_of_the_call() -> None:
    call = ToolCall(id="c", name=SCHEDULE_TOOL_NAME, arguments=_DAILY)
    said = daily_refusal(call, _EVENING, _DENVER)
    assert said == f"{DAILY_UNASKED_MSG} The next 00:30 is 2026-11-29T00:30:00."
    assert "cancel" not in said


@pytest.mark.parametrize(
    "arguments", [{**_DAILY, "in_zone": "Europe/Paris"}, {**_DAILY, "at_time": "half past"}]
)
def test_a_call_in_another_zone_or_unreadable_gets_the_refusal_alone(
    arguments: Mapping[str, object],
) -> None:
    call = ToolCall(id="c", name=SCHEDULE_TOOL_NAME, arguments=arguments)
    assert daily_refusal(call, _EVENING, _DENVER) == DAILY_UNASKED_MSG


class _Fixed:
    def __init__(self, at: datetime) -> None:
        self._at = at

    def now(self) -> datetime:
        return self._at


async def _loop(query: str, calls: tuple[ToolCall, ...]) -> tuple[list[object], list[str]]:
    ran: list[object] = []

    async def handler(arguments: Mapping[str, object]) -> str:
        ran.append(dict(arguments))
        return "scheduled"

    spec = ToolSpec(name=SCHEDULE_TOOL_NAME, description="s", parameters={})
    registry = InMemoryToolRegistry({SCHEDULE_TOOL_NAME: (spec, handler)})
    clock = _Fixed(_EVENING)
    context = ToolLoopContext(
        dispatcher=ToolDispatcher(registry, RecordingAuditSink(), clock),
        clock=clock,
        turn_id="t",
        taint=TaintLedger(),
        nonce="n",
        session_id="s",
        query=query,
        zone=_DENVER,
    )
    working = [Message(role=Role.USER, text=query, at=_EVENING, turn_id="t")]
    backend = ScriptedBrainBackend(chunks=("done",), tool_calls=calls)
    _ = [event async for event in stream_tool_loop(backend, "m", working, context)]
    return ran, [message.text for message in working if message.role is Role.TOOL]


async def test_a_daily_rule_is_refused_once_and_a_one_time_retry_runs() -> None:
    first = ToolCall(id="c1", name=SCHEDULE_TOOL_NAME, arguments=_DAILY)
    again = ToolCall(id="c2", name=SCHEDULE_TOOL_NAME, arguments=_ONCE)
    ran, results = await _loop(_PILLS, (first, again))
    assert ran == [_ONCE]
    assert DAILY_UNASKED_MSG in results[0]
    assert "The next 00:30 is 2026-11-29T00:30:00." in results[0]
    assert "scheduled" in results[1]


async def test_the_same_daily_rule_runs_when_the_model_calls_it_again() -> None:
    first = ToolCall(id="c1", name=SCHEDULE_TOOL_NAME, arguments=_DAILY)
    again = ToolCall(id="c2", name=SCHEDULE_TOOL_NAME, arguments={**_DAILY, "text": "pills"})
    ran, results = await _loop(_PILLS, (first, again))
    assert ran == [{**_DAILY, "text": "pills"}]
    assert DAILY_UNASKED_MSG in results[0]
    assert DAILY_UNASKED_MSG not in results[1]


async def test_a_daily_rule_at_another_time_is_refused_too_and_each_retry_runs() -> None:
    seven, nine = {**_DAILY, "at_time": "07:00"}, {**_DAILY, "at_time": "09:00"}
    calls = tuple(
        ToolCall(id=f"c{index}", name=SCHEDULE_TOOL_NAME, arguments=arguments)
        for index, arguments in enumerate((seven, nine, seven, nine))
    )
    ran, results = await _loop(_PILLS, calls)
    assert ran == [seven, nine]
    assert [DAILY_UNASKED_MSG in result for result in results] == [True, True, False, False]


async def test_an_unasked_midnight_daily_rule_is_refused_for_its_time_then_its_repeat() -> None:
    midnight = {**_DAILY, "at_time": "00:00"}
    calls = tuple(
        ToolCall(id=f"c{index}", name=SCHEDULE_TOOL_NAME, arguments=midnight) for index in range(3)
    )
    ran, results = await _loop("Remind me tomorrow to take my pills.", calls)
    assert ran == [midnight]
    assert [MIDNIGHT_TIME_MSG in result for result in results] == [True, False, False]
    assert [DAILY_UNASKED_MSG in result for result in results] == [False, True, False]


async def test_a_daily_rule_runs_at_once_when_the_message_states_a_repeat() -> None:
    first = ToolCall(id="c1", name=SCHEDULE_TOOL_NAME, arguments=_DAILY)
    ran, results = await _loop("Remind me every day at 00:30 to take my pills.", (first,))
    assert ran == [_DAILY]
    assert DAILY_UNASKED_MSG not in results[0]


def _round(call_id: str, arguments: Mapping[str, object], said: str) -> tuple[Message, Message]:
    call = ToolCall(id=call_id, name=SCHEDULE_TOOL_NAME, arguments=arguments)
    return (
        Message(
            role=Role.ASSISTANT, text="", at=_EVENING, turn_id=harness.TURN, tool_calls=(call,)
        ),
        Message(role=Role.TOOL, text=said, at=_EVENING, turn_id=harness.TURN, tool_call_id=call_id),
    )


def test_the_calls_refused_as_an_unstated_daily_rule_are_read_from_the_tail_by_id() -> None:
    said = f"{DAILY_UNASKED_MSG} The next 00:30 is 2026-11-29T00:30:00."
    tail = (*_round("c0", _DAILY, said), *_round("c1", _ONCE, "scheduled"))
    record = harness.prepared_slot(tail=tail).snapshot(
        turn_id=harness.TURN, session_id=harness.SESSION, requested_at=_EVENING
    )
    assert [call.id for call in daily_refused_calls(record)] == ["c0"]


async def _deep_daily(
    tail: tuple[Message, ...], arguments: Mapping[str, object] = _DAILY
) -> tuple[list[object], RecordingAuditSink]:
    ran: list[object] = []
    audit = RecordingAuditSink()

    async def handler(arguments: Mapping[str, object]) -> str:
        ran.append(dict(arguments))
        return "scheduled"

    spec = ToolSpec(name=SCHEDULE_TOOL_NAME, description="s", parameters={})
    registry = InMemoryToolRegistry({SCHEDULE_TOOL_NAME: (spec, handler)})
    clock = _Fixed(_EVENING)
    sessions = InMemorySessionStore()
    await sessions.append(
        harness.SESSION, Message(role=Role.USER, text=_PILLS, at=_EVENING, turn_id=harness.TURN)
    )
    backend = ScriptedBrainBackend(
        chunks=("done",),
        tool_calls=(ToolCall(id="c2", name=SCHEDULE_TOOL_NAME, arguments=arguments),),
    )
    capabilities = TurnCapabilities(tools=ToolDispatcher(registry, audit, clock), zone=_DENVER)
    phase = BrainPhase(sessions, backend, clock, "brain", capabilities)
    record = harness.prepared_slot(tail=tail).snapshot(
        turn_id=harness.TURN, session_id=harness.SESSION, requested_at=_EVENING
    )
    events = phase.run(record)
    try:
        _ = [event async for event in events]
    finally:
        await events.aclose()
    return ran, audit


async def test_a_deep_daily_rule_runs_when_the_cortex_was_refused_already() -> None:
    ran, audit = await _deep_daily(_round("c0", _DAILY, DAILY_UNASKED_MSG))
    assert ran == [_DAILY]
    assert [record.ok for record in audit.records] == [True]


async def test_a_first_deep_daily_rule_for_a_message_stating_no_repeat_is_refused() -> None:
    ran, audit = await _deep_daily(_round("c0", _ONCE, "scheduled"))
    assert ran == []
    assert [(record.ok, record.detail) for record in audit.records] == [(False, DAILY_UNASKED_MSG)]


async def test_a_deep_daily_rule_at_another_time_than_the_cortex_refused_is_refused() -> None:
    nine = {**_DAILY, "at_time": "09:00"}
    ran, audit = await _deep_daily(_round("c0", _DAILY, DAILY_UNASKED_MSG), nine)
    assert ran == []
    assert [(record.ok, record.detail) for record in audit.records] == [(False, DAILY_UNASKED_MSG)]
