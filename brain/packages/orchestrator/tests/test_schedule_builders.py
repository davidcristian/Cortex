import asyncio
import logging
from datetime import UTC, datetime, timedelta

import pytest
from fakeredis import FakeAsyncRedis, FakeServer

from cortex_core import (
    CalendarRule,
    EchoInferenceBackend,
    InMemoryBodyGateway,
    InMemoryScheduleStore,
    InMemorySessionStore,
    InMemoryTaskStore,
    PlacementRequest,
    PlacementTarget,
    RecordingConfirmer,
    ResourceBudgetScheduler,
    ScheduledItem,
    ScheduleKind,
    SpawnSubagentsTool,
    SubagentProfile,
    SubagentResources,
    SubagentRoster,
    SubagentRunner,
    SystemClock,
    ToolCall,
    TurnStamp,
    VramBudgetPlacer,
)
from cortex_orchestrator import (
    ScheduleConfig,
    ScheduleTicker,
    TickerSettings,
    build_builtin_tools,
    build_cortex_tools,
    build_schedule,
    build_schedule_tools,
    build_ticker,
    start_ticker,
    stop_ticker,
)
from cortex_orchestrator.schedule_builders import (
    _log_ticker_death,  # pyright: ignore[reportPrivateUsage] - the supervision hook under test
)
from cortex_session import RedisScheduleStore

_NOW = datetime(2026, 7, 12, 12, 0, 0, tzinfo=UTC)


class FixedClock:
    def now(self) -> datetime:
        return _NOW


def _spawn_tool() -> SpawnSubagentsTool:
    backend = EchoInferenceBackend()
    resources = SubagentResources(
        backends={PlacementTarget.GPU: backend, PlacementTarget.CPU: backend},
        scheduler=ResourceBudgetScheduler(4.0, 8.0),
        placer=VramBudgetPlacer(soft_cap_gb=14.0, cortex_reservation_gb=12.0),
        request=PlacementRequest("subagent", 1.0, 1.0, 1.0),
    )
    roster = SubagentRoster(
        entries={"subagent": SubagentProfile(resources=resources)}, default="subagent"
    )
    store = InMemoryTaskStore()
    runner = SubagentRunner(store, roster, FixedClock())
    return SpawnSubagentsTool(runner, store, FixedClock())


def test_build_schedule_defaults_to_disabled() -> None:
    store, _close = build_schedule(ScheduleConfig(backend="none"), "redis://ignored")
    assert store is None


def test_build_schedule_names_its_zone_at_startup(caplog: pytest.LogCaptureFixture) -> None:
    def factory(_url: str) -> RedisScheduleStore:
        return RedisScheduleStore(FakeAsyncRedis(server=FakeServer()))

    caplog.set_level(logging.INFO, logger="cortex_orchestrator.schedule_builders")
    config = ScheduleConfig(backend="redis", tz="Europe/Berlin")
    build_schedule(config, "redis://redis:6379/0", store_factory=factory)
    [record] = [r for r in caplog.records if r.getMessage() == "scheduling is on"]
    assert record.__dict__["zone"] == "Europe/Berlin"


async def test_build_schedule_redis_builds_and_closes_the_store() -> None:
    urls: list[str] = []

    def factory(url: str) -> RedisScheduleStore:
        urls.append(url)
        return RedisScheduleStore(FakeAsyncRedis(server=FakeServer()))

    store, close = build_schedule(
        ScheduleConfig(backend="redis"), "redis://redis:6379/0", store_factory=factory
    )
    assert isinstance(store, RedisScheduleStore)
    assert urls == ["redis://redis:6379/0"]
    await close()


def test_build_schedule_tools_off_when_scheduling_is_off() -> None:
    assert build_schedule_tools(ScheduleConfig(), None, FixedClock(), tasks_enabled=True) == []


def test_build_schedule_tools_names_and_accurate_advertisement() -> None:
    tools = build_schedule_tools(
        ScheduleConfig(max_active=5), InMemoryScheduleStore(), FixedClock(), tasks_enabled=False
    )
    specs = {tool.spec.name: tool.spec for tool in tools}
    assert set(specs) == {
        "schedule_task",
        "list_scheduled",
        "cancel_scheduled",
        "snooze_scheduled",
        "edit_scheduled",
    }
    assert dict(specs["schedule_task"].parameters["properties"])["kind"]["enum"] == ["reminder"]


async def test_build_schedule_tools_gives_the_add_the_deleted_chats() -> None:
    schedules, sessions = InMemoryScheduleStore(), InMemorySessionStore()
    await sessions.delete("chat-1")
    tools = build_schedule_tools(
        ScheduleConfig(), schedules, FixedClock(), tasks_enabled=False, sessions=sessions
    )
    (schedule_task,) = [tool for tool in tools if tool.spec.name == "schedule_task"]
    arguments = {"kind": "reminder", "text": "stretch", "in_seconds": 60}
    stamp = TurnStamp(session_id="chat-1", tainted=False)
    await schedule_task.invoke(
        ToolCall(id="c", name="schedule_task", arguments=arguments, stamp=stamp)
    )
    (item,) = await schedules.list_active()
    assert item.session_id == ""


def test_build_builtin_tools_composes_in_capability_order() -> None:
    spawn = _spawn_tool()
    body = InMemoryBodyGateway()
    schedule = build_schedule_tools(
        ScheduleConfig(), InMemoryScheduleStore(), FixedClock(), tasks_enabled=True
    )
    names = [tool.spec.name for tool in build_builtin_tools(spawn, body, schedule)]
    assert names == [
        "spawn_subagents",
        "get_volume",
        "set_volume",
        "schedule_task",
        "list_scheduled",
        "cancel_scheduled",
        "snooze_scheduled",
        "edit_scheduled",
    ]
    assert build_builtin_tools(None, None) == []


def test_build_ticker_off_when_scheduling_is_off() -> None:
    ticker = build_ticker(ScheduleConfig(), None, FixedClock(), spawn_tool=_spawn_tool(), body=None)
    assert ticker is None


def test_build_ticker_wires_the_loop() -> None:
    ticker = build_ticker(
        ScheduleConfig(backend="redis"),
        InMemoryScheduleStore(),
        FixedClock(),
        spawn_tool=_spawn_tool(),
        body=InMemoryBodyGateway(),
    )
    assert isinstance(ticker, ScheduleTicker)
    without_spawn = build_ticker(
        ScheduleConfig(backend="redis"),
        InMemoryScheduleStore(),
        FixedClock(),
        spawn_tool=None,
        body=None,
    )
    assert isinstance(without_spawn, ScheduleTicker)


async def test_start_and_stop_ticker_lifecycle() -> None:
    assert start_ticker(None) is None
    await stop_ticker(None, None)
    ticker = ScheduleTicker(
        InMemoryScheduleStore(),
        SystemClock(),
        TickerSettings(poll_s=0.001, lease=timedelta(minutes=5), claim_limit=8),
    )
    task = start_ticker(ticker)
    assert task is not None
    await asyncio.sleep(0.005)
    await stop_ticker(ticker, task)
    assert task.done()


async def test_stop_ticker_forces_a_cancel_past_the_grace() -> None:
    class _StuckTicker(ScheduleTicker):
        async def run(self) -> None:
            await asyncio.Event().wait()

    ticker = _StuckTicker(
        InMemoryScheduleStore(),
        SystemClock(),
        TickerSettings(poll_s=0.001, lease=timedelta(minutes=5), claim_limit=8),
    )
    task = start_ticker(ticker)
    assert task is not None
    await stop_ticker(ticker, task, grace_s=0.01)
    assert task.cancelled()


async def test_log_ticker_death_covers_each_ending() -> None:
    async def boom() -> None:
        msg = "ticker bug"
        raise RuntimeError(msg)

    failed = asyncio.get_running_loop().create_task(boom())
    await asyncio.gather(failed, return_exceptions=True)
    _log_ticker_death(failed)

    async def forever() -> None:
        await asyncio.Event().wait()

    cancelled = asyncio.get_running_loop().create_task(forever())
    cancelled.cancel()
    await asyncio.gather(cancelled, return_exceptions=True)
    _log_ticker_death(cancelled)


async def test_the_configured_zone_reaches_every_rendering_builtin() -> None:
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
    tools = build_schedule_tools(
        ScheduleConfig(tz="Europe/Bucharest"), store, FixedClock(), tasks_enabled=True
    )
    specs = {tool.spec.name: tool.spec for tool in tools}
    invoke = {tool.spec.name: tool.invoke for tool in tools}
    at = specs["schedule_task"].parameters["properties"]["at"]["description"]
    assert "read as Europe/Bucharest local time" in at
    assert "due time (Europe/Bucharest)" in specs["list_scheduled"].description
    listed = await invoke["list_scheduled"](ToolCall(id="c1", name="list_scheduled", arguments={}))
    assert "due 2026-07-12T15:05:00+03:00" in listed.content
    snoozed = await invoke["snooze_scheduled"](
        ToolCall(id="c2", name="snooze_scheduled", arguments={"id": "item-1", "for_seconds": 3600})
    )
    assert "now due 2026-07-12T16:00:00+03:00" in snoozed.content


async def _rearm_of_a_nine_am_rule(config: ScheduleConfig) -> datetime:
    """Fire a 09:00 calendar reminder through a built ticker and report its next due time."""
    store = InMemoryScheduleStore()
    await store.add(
        ScheduledItem(
            id="cal-1",
            kind=ScheduleKind.REMINDER,
            text="stretch",
            session_id="",
            due_at=_NOW,
            created_at=_NOW,
            rule=CalendarRule(hour=9, minute=0),
        )
    )
    ticker = build_ticker(config, store, FixedClock(), spawn_tool=None, body=None)
    assert ticker is not None
    await ticker.run_once()
    (item,) = await store.list_active()
    return item.due_at


async def test_build_ticker_threads_the_configured_zone_into_its_settings() -> None:
    config = ScheduleConfig(backend="redis", tz="Europe/Bucharest")
    assert await _rearm_of_a_nine_am_rule(config) == datetime(2026, 7, 13, 6, 0, tzinfo=UTC)


async def test_build_ticker_defaults_to_utc_like_the_built_ins() -> None:
    assert await _rearm_of_a_nine_am_rule(ScheduleConfig(backend="redis")) == datetime(
        2026, 7, 13, 9, 0, tzinfo=UTC
    )


async def test_the_cortex_dispatcher_shows_the_cancel_card_in_the_display_zone_when_tainted() -> (
    None
):
    store = InMemoryScheduleStore()
    await store.add(
        ScheduledItem(
            id="item-1",
            kind=ScheduleKind.REMINDER,
            text="water the plants",
            session_id="s",
            due_at=_NOW,
            created_at=_NOW,
        )
    )
    builtins = build_schedule_tools(
        ScheduleConfig(tz="Europe/Berlin"), store, FixedClock(), tasks_enabled=False
    )
    confirmer = RecordingConfirmer(answer=True)
    cortex = build_cortex_tools(None, builtins, FixedClock(), confirmer=confirmer)
    assert cortex is not None
    result = await cortex.dispatch(
        ToolCall(id="c", name="cancel_scheduled", arguments={"id": "item-1"}),
        stamp=TurnStamp(tainted=True),
        confirm_required=True,
    )
    assert result.content == "cancelled item-1"
    (request,) = confirmer.requests
    assert "due 2026-07-12T14:00:00+02:00" in request.reason
    assert request.reason.endswith(": water the plants")
