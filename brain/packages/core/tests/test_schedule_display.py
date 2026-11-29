from datetime import UTC, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from cortex_core import (
    DisplayZone,
    InMemoryScheduleStore,
    ListScheduledTool,
    ScheduledItem,
    ScheduleKind,
    ScheduleTaskTool,
    SnoozeScheduledTool,
    ToolCall,
    TurnStamp,
    ZoneContext,
)

_ZONE = DisplayZone(name="Europe/Bucharest", tz=ZoneInfo("Europe/Bucharest"))
_ZONES = ZoneContext(default=_ZONE)
_NOW = datetime(2026, 7, 12, 12, 0, 0, tzinfo=UTC)


class FixedClock:
    def now(self) -> datetime:
        return _NOW


def _call(arguments: dict[str, Any]) -> ToolCall:
    return ToolCall(
        id="c1",
        name="schedule_task",
        arguments=arguments,
        stamp=TurnStamp(session_id="", tainted=False),
    )


def _schedule_tool(store: InMemoryScheduleStore) -> ScheduleTaskTool:
    return ScheduleTaskTool(
        store,
        FixedClock(),
        tasks_enabled=True,
        max_active=32,
        zones=_ZONES,
        item_id_factory=lambda: "item-1",
    )


def test_the_creation_spec_names_the_zone_and_no_time() -> None:
    spec = _schedule_tool(InMemoryScheduleStore()).spec
    assert "2026-07-12" not in spec.description
    assert "UTC" not in spec.description
    assert "Europe/Bucharest" in spec.parameters["properties"]["at_time"]["description"]


def test_the_at_parameter_advertises_the_fold() -> None:
    spec = _schedule_tool(InMemoryScheduleStore()).spec
    assert (
        "read as Europe/Bucharest local time" in spec.parameters["properties"]["at"]["description"]
    )


def test_the_listing_spec_names_the_zone() -> None:
    description = ListScheduledTool(
        InMemoryScheduleStore(), FixedClock(), zone=_ZONE
    ).spec.description
    assert "due time (Europe/Bucharest)" in description


async def test_creation_confirms_in_local_time_but_stores_the_utc_instant() -> None:
    store = InMemoryScheduleStore()
    result = await _schedule_tool(store).invoke(
        _call({"kind": "reminder", "text": "tea", "in_seconds": 3600})
    )
    assert not result.is_error
    assert "due 2026-07-12T16:00:00+03:00" in result.content
    stored = (await store.list_active())[0]
    assert stored.due_at == datetime(2026, 7, 12, 13, 0, 0, tzinfo=UTC)


async def test_an_offset_less_at_reads_as_zone_local() -> None:
    store = InMemoryScheduleStore()
    result = await _schedule_tool(store).invoke(
        _call({"kind": "reminder", "text": "call", "at": "2026-07-12T18:00:00"})
    )
    assert not result.is_error
    assert "due 2026-07-12T18:00:00+03:00" in result.content
    assert (await store.list_active())[0].due_at == datetime(2026, 7, 12, 15, 0, 0, tzinfo=UTC)


async def test_an_explicit_offset_still_wins() -> None:
    store = InMemoryScheduleStore()
    result = await _schedule_tool(store).invoke(
        _call({"kind": "reminder", "text": "call", "at": "2026-07-12T18:00:00+00:00"})
    )
    assert not result.is_error
    assert "due 2026-07-12T21:00:00+03:00" in result.content
    assert (await store.list_active())[0].due_at == datetime(2026, 7, 12, 18, 0, 0, tzinfo=UTC)


async def test_the_listing_renders_local() -> None:
    store = InMemoryScheduleStore()
    await store.add(
        ScheduledItem(
            id="item-1",
            kind=ScheduleKind.REMINDER,
            text="tea",
            session_id="",
            due_at=datetime(2026, 7, 12, 13, 0, 0, tzinfo=UTC),
            created_at=_NOW,
        )
    )
    result = await ListScheduledTool(store, FixedClock(), zone=_ZONE).invoke(
        ToolCall(id="c2", name="list_scheduled", arguments={})
    )
    assert "due 2026-07-12T16:00:00+03:00" in result.content


async def test_the_snooze_confirmation_renders_local() -> None:
    store = InMemoryScheduleStore()
    await store.add(
        ScheduledItem(
            id="item-1",
            kind=ScheduleKind.REMINDER,
            text="tea",
            session_id="",
            due_at=_NOW + timedelta(minutes=5),
            created_at=_NOW,
        )
    )
    result = await SnoozeScheduledTool(store, FixedClock(), zone=_ZONE).invoke(
        ToolCall(id="c3", name="snooze_scheduled", arguments={"id": "item-1", "for_seconds": 3600})
    )
    assert not result.is_error
    assert "now due 2026-07-12T16:00:00+03:00" in result.content


class _SecondPassClock:
    def now(self) -> datetime:
        return datetime(2026, 10, 25, 1, 10, 0, tzinfo=UTC)


async def test_an_offset_less_at_in_the_second_pass_of_a_repeated_hour_is_still_ahead() -> None:
    store = InMemoryScheduleStore()
    tool = ScheduleTaskTool(
        store, _SecondPassClock(), tasks_enabled=False, max_active=32, zones=_ZONES
    )
    result = await tool.invoke(
        _call({"kind": "reminder", "text": "oven", "at": "2026-10-25T03:30:00"})
    )
    assert not result.is_error
    assert "due 2026-10-25T03:30:00+02:00" in result.content
    assert (await store.list_active())[0].due_at == datetime(2026, 10, 25, 1, 30, 0, tzinfo=UTC)


class _AfterUtcMidnightHere:
    def now(self) -> datetime:
        return datetime(2026, 7, 12, 22, 30, 0, tzinfo=UTC)


async def test_the_confirmation_counts_the_day_in_the_display_zone() -> None:
    tool = ScheduleTaskTool(
        InMemoryScheduleStore(),
        _AfterUtcMidnightHere(),
        tasks_enabled=True,
        max_active=32,
        zones=_ZONES,
        item_id_factory=lambda: "item-1",
    )
    result = await tool.invoke(
        _call({"kind": "reminder", "text": "call", "at": "2026-07-13T09:00"})
    )
    assert result.content == "scheduled reminder item-1: due 2026-07-13T09:00:00+03:00 (today)"
