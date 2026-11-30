import asyncio
import gc
import logging
import os
import signal
import socket
import struct
import weakref
from collections.abc import AsyncIterator, Callable, Sequence
from typing import cast

import grpc
import pytest
from grpc import aio

from cortex_core import (
    EchoInferenceBackend,
    GenerationBounds,
    InferenceEvent,
    InMemorySessionStore,
    JsonSchema,
    Message,
    Role,
    SystemClock,
    TextChunk,
    ToolSpec,
    TurnEngine,
)
from cortex_orchestrator import (
    ERROR_CODE_BRAIN_STOPPING,
    BrainService,
    RpcServerConfig,
    serve,
)
from cortex_orchestrator.converse_stream import (
    BRAIN_STOPPING_MESSAGE,
    BRAIN_STOPPING_REFUSED_MESSAGE,
    ConverseStream,
)
from cortex_orchestrator.server import (
    _SHUTDOWN_GRACE_SECONDS,  # pyright: ignore[reportPrivateUsage] - the stop under test
    BRAIN_STOPPING_DETAIL,
    _stop,  # pyright: ignore[reportPrivateUsage] - the stop under test
)
from cortex_seam import (
    BrainServiceStub,
    ClientEvent,
    HealthReply,
    HealthRequest,
    ServerEvent,
    UserTurn,
)

_STREAM_LOGGER = "cortex_orchestrator.converse_stream"


class _PausingBackend:
    """Streams one chunk, waits `pause_s`, then streams the last one."""

    def __init__(self, pause_s: float) -> None:
        self._pause_s = pause_s
        self.closed = asyncio.Event()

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
        try:
            yield TextChunk("cut short")
            await asyncio.sleep(self._pause_s)
            yield TextChunk(" and done")
        finally:
            self.closed.set()


def _free_loopback_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port: int = sock.getsockname()[1]
    return port


def _open_converse(stub: BrainServiceStub) -> aio.StreamStreamCall[ClientEvent, ServerEvent]:
    converse = stub.Converse  # pyright: ignore[reportUnknownMemberType, reportUnknownVariableType]
    return cast("aio.StreamStreamCall[ClientEvent, ServerEvent]", converse())


def _kinds(events: Sequence[ServerEvent]) -> list[str | None]:
    return [event.WhichOneof("event") for event in events]


async def _serving(
    engine: TurnEngine, store: InMemorySessionStore, drain_s: float
) -> tuple["asyncio.Task[None]", str]:
    port = _free_loopback_port()
    config = RpcServerConfig(host="127.0.0.1", port=port)
    task = asyncio.create_task(serve(config, lambda _c, _p: engine, store, drain_s=drain_s))
    address = f"127.0.0.1:{port}"
    async with aio.insecure_channel(address) as channel:
        await asyncio.wait_for(channel.channel_ready(), timeout=10)
    return task, address


async def test_a_turn_in_flight_at_shutdown_ends_as_a_stop_and_says_why() -> None:
    store = InMemorySessionStore()
    backend = _PausingBackend(3600)
    task, address = await _serving(TurnEngine(store, backend, SystemClock()), store, 0.2)
    try:
        async with aio.insecure_channel(address) as channel:
            call = _open_converse(BrainServiceStub(channel))
            await call.write(ClientEvent(session_id="s", user_turn=UserTurn(text="an essay")))
            responses = aiter(call)
            first = await anext(responses)
            os.kill(os.getpid(), signal.SIGTERM)
            rest = [event async for event in responses]
            code = await call.code()
        await asyncio.wait_for(task, timeout=10)
    finally:
        task.cancel()
    assert first.text_delta.text == "cut short"
    assert _kinds(rest)[-1] == "error"
    assert rest[-1].error.code == ERROR_CODE_BRAIN_STOPPING
    assert "turn_complete" not in _kinds(rest)
    assert code is grpc.StatusCode.OK
    assert backend.closed.is_set()
    assert [(m.role, m.text) for m in await store.history("s")] == [(Role.USER, "an essay")]


async def test_a_turn_that_ends_within_the_drain_is_stored_whole() -> None:
    store = InMemorySessionStore()
    engine = TurnEngine(store, _PausingBackend(0.5), SystemClock())
    task, address = await _serving(engine, store, 60.0)
    try:
        async with aio.insecure_channel(address) as channel:
            call = _open_converse(BrainServiceStub(channel))
            await call.write(ClientEvent(session_id="s", user_turn=UserTurn(text="hello")))
            await call.done_writing()
            responses = aiter(call)
            await anext(responses)
            os.kill(os.getpid(), signal.SIGTERM)
            events = [event async for event in responses]
        await asyncio.wait_for(task, timeout=10)
    finally:
        task.cancel()
    assert _kinds(events)[-1] == "turn_complete"
    assert "error" not in _kinds(events)
    assert [(m.role, m.text) for m in await store.history("s")] == [
        (Role.USER, "hello"),
        (Role.ASSISTANT, "cut short and done"),
    ]


async def _forward(source: asyncio.StreamReader, sink: asyncio.StreamWriter) -> None:
    try:
        while data := await source.read(65536):
            sink.write(data)
            await sink.drain()
    except ConnectionError:
        pass


async def _deliver(queue: "asyncio.Queue[tuple[float, bytes]]", sink: asyncio.StreamWriter) -> None:
    loop = asyncio.get_running_loop()
    while True:
        due, data = await queue.get()
        await asyncio.sleep(due - loop.time())
        sink.write(data)


async def _forward_late(
    source: asyncio.StreamReader, sink: asyncio.StreamWriter, delay_s: float
) -> None:
    loop = asyncio.get_running_loop()
    queue: asyncio.Queue[tuple[float, bytes]] = asyncio.Queue()
    delivering = asyncio.create_task(_deliver(queue, sink))
    try:
        while data := await source.read(65536):
            queue.put_nowait((loop.time() + delay_s, data))
    except ConnectionError:
        pass
    delivering.cancel()
    sock = cast("socket.socket", sink.get_extra_info("socket"))
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
    sink.transport.abort()


async def _late_proxy(address: str, delay_s: float) -> tuple[asyncio.Server, str]:
    """A proxy that delays what the brain sends, and resets the client when the brain closes."""
    upstream = int(address.rsplit(":", 1)[1])

    async def connect(client_in: asyncio.StreamReader, client_out: asyncio.StreamWriter) -> None:
        brain_in, brain_out = await asyncio.open_connection("127.0.0.1", upstream)
        await asyncio.gather(
            _forward(client_in, brain_out), _forward_late(brain_in, client_out, delay_s)
        )

    proxy = await asyncio.start_server(connect, "127.0.0.1", 0)
    port: int = proxy.sockets[0].getsockname()[1]
    return proxy, f"127.0.0.1:{port}"


async def test_the_end_of_a_turn_reaches_a_client_whose_link_is_slower_than_a_reset() -> None:
    store = InMemorySessionStore()
    engine = TurnEngine(store, _PausingBackend(0.5), SystemClock())
    task, address = await _serving(engine, store, 60.0)
    proxy, late_address = await _late_proxy(address, 0.2)
    try:
        async with aio.insecure_channel(late_address) as channel:
            call = _open_converse(BrainServiceStub(channel))
            await call.write(ClientEvent(session_id="s", user_turn=UserTurn(text="hello")))
            await call.done_writing()
            responses = aiter(call)
            await anext(responses)
            os.kill(os.getpid(), signal.SIGTERM)
            events = [event async for event in responses]
            code = await call.code()
        await asyncio.wait_for(task, timeout=10)
    finally:
        task.cancel()
        proxy.close()
    assert _kinds(events) == ["text_delta", "turn_complete"]
    assert code is grpc.StatusCode.OK


async def test_an_open_stream_with_no_turn_ends_without_an_error() -> None:
    store = InMemorySessionStore()
    engine = TurnEngine(store, EchoInferenceBackend(), SystemClock())
    task, address = await _serving(engine, store, 0.2)
    try:
        async with aio.insecure_channel(address) as channel:
            call = _open_converse(BrainServiceStub(channel))
            await call.write(ClientEvent(session_id="s", user_turn=UserTurn(text="hello")))
            async for event in call:
                if event.WhichOneof("event") == "turn_complete":
                    break
            os.kill(os.getpid(), signal.SIGTERM)
            events = [event async for event in call]
            code = await call.code()
        await asyncio.wait_for(task, timeout=10)
    finally:
        task.cancel()
    assert events == []
    assert code is grpc.StatusCode.OK


async def _input_held_open(first: ClientEvent) -> AsyncIterator[ClientEvent]:
    yield first
    await asyncio.sleep(3600)


async def test_shut_down_ends_the_turn_before_it_sends_the_reason(
    caplog: pytest.LogCaptureFixture,
) -> None:
    store = InMemorySessionStore()
    backend = _PausingBackend(3600)
    engine = TurnEngine(store, backend, SystemClock())
    stream = ConverseStream(lambda _c, _p: engine, turn_id_factory=lambda: "t-1")
    first = ClientEvent(session_id="s9", user_turn=UserTurn(text="an essay"))
    events = stream.events(_input_held_open(first))
    try:
        while (await anext(events)).WhichOneof("event") != "text_delta":
            pass
        with caplog.at_level(logging.WARNING, logger=_STREAM_LOGGER):
            await stream.shut_down()
        reason = await anext(events)
        closed_before_the_reason = backend.closed.is_set()
        rest = [event async for event in events]
    finally:
        await events.aclose()
    assert reason.error.code == ERROR_CODE_BRAIN_STOPPING
    assert closed_before_the_reason
    assert rest == []
    (record,) = caplog.records
    assert record.__dict__["session_id"] == "s9"
    assert record.__dict__["turn_id"] == "t-1"


class _EndingContext:
    """Stands in for a servicer context: keeps the done callbacks and runs them on `end`."""

    def __init__(self) -> None:
        self._callbacks: list[Callable[[object], None]] = []

    def add_done_callback(self, callback: Callable[[object], None]) -> None:
        self._callbacks.append(callback)

    def end(self) -> None:
        for callback in self._callbacks:
            callback(self)


def _context(fake: _EndingContext) -> aio.ServicerContext[ClientEvent, ServerEvent]:
    return cast("aio.ServicerContext[ClientEvent, ServerEvent]", fake)


def _live_streams() -> list[ConverseStream]:
    return [item for item in gc.get_objects() if isinstance(item, ConverseStream)]


async def _one_turn() -> AsyncIterator[ClientEvent]:
    yield ClientEvent(session_id="s", user_turn=UserTurn(text="hello"))


async def test_the_service_keeps_no_stream_that_ended() -> None:
    store = InMemorySessionStore()
    engine = TurnEngine(store, EchoInferenceBackend(), SystemClock())
    service = BrainService(lambda _c, _p: engine, store)
    known = _live_streams()
    events = service.Converse(_one_turn(), _context(_EndingContext()))
    first = await anext(events)
    (stream,) = [item for item in _live_streams() if all(item is not old for old in known)]
    ended = weakref.ref(stream)
    del stream, known
    rest = [event async for event in events]
    gc.collect()
    assert _kinds([first, *rest])[-1] == "turn_complete"
    assert ended() is None


async def test_a_stream_opened_while_the_brain_stops_gets_the_reason_at_once() -> None:
    store = InMemorySessionStore()
    engine = TurnEngine(store, EchoInferenceBackend(), SystemClock())
    service = BrainService(lambda _c, _p: engine, store)
    await service.end_streams(0.0, 0.0)
    events = [event async for event in service.Converse(_one_turn(), _context(_EndingContext()))]
    assert _kinds(events) == ["error"]
    assert events[0].error.code == ERROR_CODE_BRAIN_STOPPING
    assert events[0].error.message == BRAIN_STOPPING_REFUSED_MESSAGE
    assert events[0].error.message != BRAIN_STOPPING_MESSAGE
    assert not await store.history("s")


async def test_health_is_not_ready_once_the_brain_stops() -> None:
    store = InMemorySessionStore()
    engine = TurnEngine(store, EchoInferenceBackend(), SystemClock())
    service = BrainService(lambda _c, _p: engine, store)
    context = cast("aio.ServicerContext[HealthRequest, HealthReply]", None)
    before = await service.Health(HealthRequest(), context)
    await service.end_streams(0.0, 0.0)
    after = await service.Health(HealthRequest(), context)
    assert before.ready
    assert (after.ready, after.detail) == (False, BRAIN_STOPPING_DETAIL)


async def test_ending_the_streams_waits_for_a_call_that_never_ends_only_for_the_grace() -> None:
    store = InMemorySessionStore()
    engine = TurnEngine(store, EchoInferenceBackend(), SystemClock())
    service = BrainService(lambda _c, _p: engine, store)
    events = [event async for event in service.Converse(_one_turn(), _context(_EndingContext()))]
    loop = asyncio.get_running_loop()
    began = loop.time()
    await asyncio.wait_for(service.end_streams(0.0, 0.3), timeout=10)
    assert loop.time() - began >= 0.3
    assert _kinds(events)[-1] == "turn_complete"


async def test_ending_the_streams_returns_once_the_last_call_has_ended() -> None:
    store = InMemorySessionStore()
    engine = TurnEngine(store, EchoInferenceBackend(), SystemClock())
    service = BrainService(lambda _c, _p: engine, store)
    context = _EndingContext()
    events = [event async for event in service.Converse(_one_turn(), _context(context))]
    loop = asyncio.get_running_loop()
    loop.call_later(0.1, context.end)
    began = loop.time()
    await asyncio.wait_for(service.end_streams(0.0, 3600.0), timeout=10)
    assert loop.time() - began >= 0.1
    assert _kinds(events)[-1] == "turn_complete"


async def _turn_after(delay_s: float, *, turn: bool = True) -> AsyncIterator[ClientEvent]:
    await asyncio.sleep(delay_s)
    if turn:
        yield ClientEvent(session_id="s", user_turn=UserTurn(text="hello"))
        await asyncio.sleep(3600)


async def _stop_while_open(
    service: BrainService, client_events: AsyncIterator[ClientEvent], drain_s: float
) -> tuple[list[ServerEvent], float]:
    async def read() -> list[ServerEvent]:
        return [
            event async for event in service.Converse(client_events, _context(_EndingContext()))
        ]

    reading = asyncio.ensure_future(read())
    await asyncio.sleep(0.01)
    loop = asyncio.get_running_loop()
    began = loop.time()
    await asyncio.wait_for(service.end_streams(drain_s, 0.0), timeout=10)
    took = loop.time() - began
    return await asyncio.wait_for(reading, timeout=10), took


async def test_a_turn_read_after_the_stop_begins_completes_before_its_stream_ends() -> None:
    store = InMemorySessionStore()
    engine = TurnEngine(store, EchoInferenceBackend(), SystemClock())
    service = BrainService(lambda _c, _p: engine, store)
    events, _ = await _stop_while_open(service, _turn_after(0.05), 3600.0)
    assert _kinds(events)[-1:] == ["turn_complete"]
    assert [message.text for message in await store.history("s")][:1] == ["hello"]


async def test_a_stream_whose_input_ends_with_no_turn_does_not_hold_the_stop() -> None:
    store = InMemorySessionStore()
    engine = TurnEngine(store, EchoInferenceBackend(), SystemClock())
    service = BrainService(lambda _c, _p: engine, store)
    events, _ = await _stop_while_open(service, _turn_after(0.05, turn=False), 3600.0)
    assert events == []
    assert not await store.history("s")


async def test_an_open_stream_that_sends_no_turn_ends_with_no_event_once_the_drain_ends() -> None:
    store = InMemorySessionStore()
    engine = TurnEngine(store, EchoInferenceBackend(), SystemClock())
    service = BrainService(lambda _c, _p: engine, store)
    events, took = await _stop_while_open(service, _turn_after(3600, turn=False), 0.2)
    assert events == []
    assert took >= 0.2


class _StoppingServer:
    """Stands in for a gRPC server: keeps the grace each stop was given."""

    def __init__(self) -> None:
        self.graces: list[float | None] = []

    async def stop(self, grace: float | None) -> None:
        self.graces.append(grace)


async def test_the_server_stop_gets_only_what_the_call_wait_left_of_the_grace() -> None:
    store = InMemorySessionStore()
    engine = TurnEngine(store, EchoInferenceBackend(), SystemClock())
    service = BrainService(lambda _c, _p: engine, store)
    context = _EndingContext()
    events = [event async for event in service.Converse(_one_turn(), _context(context))]
    asyncio.get_running_loop().call_later(0.3, context.end)
    server = _StoppingServer()
    await asyncio.wait_for(_stop(cast("aio.Server", server), service, 0.0), timeout=10)
    (grace,) = server.graces
    assert grace is not None
    assert 0.0 < grace <= _SHUTDOWN_GRACE_SECONDS - 0.3
    assert _kinds(events)[-1] == "turn_complete"
