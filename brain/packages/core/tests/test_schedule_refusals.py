from collections.abc import AsyncIterator, Mapping, Sequence
from datetime import UTC, datetime
from zoneinfo import ZoneInfo

import pytest

from cortex_core import (
    SCHEDULE_TOOL_NAME,
    DisplayZone,
    GenerationBounds,
    InferenceEvent,
    InMemoryToolRegistry,
    JsonSchema,
    Message,
    RecordingAuditSink,
    Role,
    TaintLedger,
    TextChunk,
    ToolCall,
    ToolDispatcher,
    ToolSpec,
)
from cortex_core.schedule_daily_unasked import DAILY_UNASKED_MSG
from cortex_core.schedule_midnight import MIDNIGHT_TIME_MSG
from cortex_core.schedule_offset import OFFSET_DATE_MSG
from cortex_core.schedule_weekly import WEEKLY_DAY_MSG
from cortex_core.schedule_yearly import YEARLY_DATE_MSG
from cortex_core.tool_loop import ToolLoopContext, stream_tool_loop

_DENVER = DisplayZone(name="America/Denver", tz=ZoneInfo("America/Denver"))
# 22:10 on Saturday 2026-11-28 in Denver.
_EVENING = datetime(2026, 11, 29, 5, 10, tzinfo=UTC)
_DENTIST = "Remind me at 9 to call the dentist and to email my boss."
_DECEMBER = "Remind me on 3 December to call the dentist and on 5 December to email my boss."
_BARBER = "Remember that I have the barber on Tuesday. Give me a shout at 8 that morning."
_BIRTHDAY = "Note that my mother's birthday is on 1 January, and remind me the day before."
_MAY = "Note that my mother's birthday is on 12 May, and remind me of it the day before."
_PAIRS: list[tuple[str, Mapping[str, object], Mapping[str, object], str]] = [
    (
        _DENTIST,
        {"kind": "reminder", "text": "call the dentist", "at_time": "09:00"},
        {"kind": "reminder", "text": "email my boss", "at_time": "09:00"},
        DAILY_UNASKED_MSG,
    ),
    (
        _DECEMBER,
        {"kind": "reminder", "text": "call the dentist", "at": "2026-12-03T00:00:00"},
        {"kind": "reminder", "text": "email my boss", "at": "2026-12-05T00:00:00"},
        MIDNIGHT_TIME_MSG,
    ),
    (
        _BARBER,
        {"text": "barber", "at_time": "08:00", "on_days": ["tue"]},
        {"text": "barber again", "at_time": "08:00", "on_days": ["tue"]},
        WEEKLY_DAY_MSG,
    ),
    (
        _BIRTHDAY,
        {"text": "mother's birthday", "at_time": "09:00", "on_dates": ["01-31"]},
        {"text": "mother's birthday", "at": "2027-01-01T09:00:00Z"},
        OFFSET_DATE_MSG,
    ),
    (
        _MAY,
        {"text": "mother's birthday", "at_time": "09:00", "on_month_days": [11]},
        {"text": "mother's birthday soon", "at_time": "09:00", "on_month_days": [11]},
        YEARLY_DATE_MSG,
    ),
]


class _Fixed:
    def now(self) -> datetime:
        return _EVENING


class _RoundsBackend:
    """Emits one scripted round of calls per step, then a plain answer."""

    def __init__(self, rounds: Sequence[Sequence[ToolCall]]) -> None:
        self._rounds = list(rounds)
        self._step = 0

    async def stream(
        self,
        model: str,
        messages: Sequence[Message],
        *,
        tools: Sequence[ToolSpec] = (),
        schema: JsonSchema | None = None,
        bounds: GenerationBounds | None = None,
    ) -> AsyncIterator[InferenceEvent]:
        del model, messages, tools, schema, bounds
        step, self._step = self._step, self._step + 1
        if step >= len(self._rounds):
            yield TextChunk("done")
            return
        for call in self._rounds[step]:
            yield call


async def _loop(
    query: str, rounds: Sequence[Sequence[Mapping[str, object]]]
) -> tuple[list[object], list[str]]:
    ran: list[object] = []

    async def handler(arguments: Mapping[str, object]) -> str:
        ran.append(dict(arguments))
        return "scheduled"

    spec = ToolSpec(name=SCHEDULE_TOOL_NAME, description="s", parameters={})
    registry = InMemoryToolRegistry({SCHEDULE_TOOL_NAME: (spec, handler)})
    audit = RecordingAuditSink()
    context = ToolLoopContext(
        dispatcher=ToolDispatcher(registry, audit, _Fixed()),
        clock=_Fixed(),
        turn_id="t",
        taint=TaintLedger(),
        nonce="n",
        session_id="s",
        query=query,
        zone=_DENVER,
    )
    working = [Message(role=Role.USER, text=query, at=_EVENING, turn_id="t")]
    calls = [
        [
            ToolCall(id=f"c{step}{index}", name=SCHEDULE_TOOL_NAME, arguments=arguments)
            for index, arguments in enumerate(round_arguments)
        ]
        for step, round_arguments in enumerate(rounds)
    ]
    _ = [event async for event in stream_tool_loop(_RoundsBackend(calls), "m", working, context)]
    return ran, [record.detail for record in audit.records]


@pytest.mark.parametrize(("query", "first", "second", "refusal"), _PAIRS)
async def test_every_call_of_a_round_a_refusal_reads_is_refused_and_its_retries_run(
    query: str, first: Mapping[str, object], second: Mapping[str, object], refusal: str
) -> None:
    ran, details = await _loop(query, [[first, second], [first, second]])
    assert ran == [dict(first), dict(second)]
    assert details[:2] == [refusal, refusal]
    assert refusal not in details[2:]


@pytest.mark.parametrize(("query", "first", "second", "refusal"), _PAIRS)
async def test_a_refusal_one_round_earlier_lets_every_call_of_the_next_round_run(
    query: str, first: Mapping[str, object], second: Mapping[str, object], refusal: str
) -> None:
    ran, details = await _loop(query, [[first], [first, second]])
    assert ran == [dict(first), dict(second)]
    assert details[0] == refusal
    assert refusal not in details[1:]


async def test_a_daily_rule_at_a_time_refused_this_round_is_refused_at_each_time() -> None:
    seven = {"kind": "reminder", "text": "stretch", "at_time": "07:00"}
    nine = {"kind": "reminder", "text": "call the dentist", "at_time": "09:00"}
    ran, details = await _loop(_DENTIST, [[seven, nine, nine], [nine]])
    assert ran == [nine]
    assert details[:3] == [DAILY_UNASKED_MSG] * 3
    assert details[3] != DAILY_UNASKED_MSG
