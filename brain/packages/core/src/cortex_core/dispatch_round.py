"""Running one planned round of tool dispatches, and the context each round is given."""

from collections.abc import AsyncGenerator, Mapping
from dataclasses import dataclass, field, replace

from cortex_core.cadence import CadenceWatch
from cortex_core.conversation import Message
from cortex_core.dispatch import DispatchRefusal, ToolDispatcher
from cortex_core.forget_opened_earlier import unkept_since
from cortex_core.forget_permit import call_text
from cortex_core.forget_unsaid import forget_unsaid
from cortex_core.forget_value_unasked import value_unasked
from cortex_core.handoff import EscalationSlot
from cortex_core.inference import GenerationBounds, JsonSchema
from cortex_core.loop_events import StepOutcome, ToolStep, step_summary
from cortex_core.memory_forget import FORGET_UNTRUSTED_TOOL_NAME
from cortex_core.memory_forget_chosen import FORGET_CHOSEN_TOOL_NAME
from cortex_core.ports import Clock
from cortex_core.progress import ProgressSink, hold_wait
from cortex_core.provenance import SourceKind, as_source
from cortex_core.schedule_cancelled import cancelled_after
from cortex_core.schedule_claim import stored_time
from cortex_core.schedule_daily import daily_after
from cortex_core.schedule_daily_unasked import daily_refusal, daily_unasked
from cortex_core.schedule_first_fire import early_first_fire_after
from cortex_core.schedule_made_repeating import made_repeating_after
from cortex_core.schedule_midnight import midnight_unasked
from cortex_core.schedule_offset import offset_date_wrong, offset_refusal
from cortex_core.schedule_time import UTC_DISPLAY, DisplayZone
from cortex_core.schedule_weekday import weekday_off_after
from cortex_core.schedule_weekly import stores_once, weekly_refusal, weekly_unasked
from cortex_core.schedule_weekly_stored import weekly_after
from cortex_core.schedule_yearly import monthly_for_yearly, same_month_days, stores_monthly
from cortex_core.stops import StopLedger
from cortex_core.tool_budget import DispatchBudget
from cortex_core.tool_cut import RESULT_ROOM_CHARS, ResultRoom
from cortex_core.tool_round import RoundPlan, result_message
from cortex_core.tool_salience import asks_the_same
from cortex_core.tool_tail import tail_count
from cortex_core.tools import ToolCall, ToolResult, ToolSpec, Trust, TurnStamp
from cortex_core.untrusted import TaintLedger, says_declined
from cortex_core.waits import GENERATING, TOOL_RUNNING, Wait

_MESSAGE_REFUSALS = frozenset(
    {DispatchRefusal.UNASKED, DispatchRefusal.FORGET_UNREQUESTED, DispatchRefusal.FORGET_UNSAID}
)


@dataclass(frozen=True, slots=True)
class ToolLoopContext:
    """The collaborators of one tool loop, bundled to stay under the argument limit."""

    dispatcher: ToolDispatcher | None
    clock: Clock
    turn_id: str
    taint: TaintLedger
    nonce: str
    session_id: str
    task_id: str = ""
    item_id: str = ""
    schema: JsonSchema | None = None
    bounds: GenerationBounds | None = None
    budget: DispatchBudget = field(default_factory=DispatchBudget)
    progress: ProgressSink | None = None
    escalation: EscalationSlot | None = None
    cadence: CadenceWatch | None = None
    stops: StopLedger | None = None
    generating: Wait = GENERATING
    # The calls the person pressed Deny on in this loop, so an identical one is not asked again.
    declined: list[ToolCall] = field(default_factory=list[ToolCall])
    # The characters of tool results already in ``working`` from a loop this one continues.
    results_spent: int = 0
    # The characters of tool results this loop's request has room for, from its tier's context.
    room_chars: int = RESULT_ROOM_CHARS
    # The person's message, read against the listed tools for those it did not ask for.
    query: str = ""
    # The monthly schedule calls refused for a yearly date in a loop this one continues.
    yearly_refused: tuple[ToolCall, ...] = ()
    # The 00:00 schedule calls refused in a loop this one continues; the next one runs.
    midnight_refused: tuple[ToolCall, ...] = ()
    # The wrong-date, weekly and daily schedule calls refused in a loop this one continues.
    offset_refused: tuple[ToolCall, ...] = ()
    weekly_refused: tuple[ToolCall, ...] = ()
    daily_refused: tuple[ToolCall, ...] = ()
    # The person's zone, in which a refusal counts the date it names from today.
    zone: DisplayZone = UTC_DISPLAY
    # Whether memory stores a tainted turn, so a forget result note says only what is true.
    record_tainted_memory: bool = False

    @property
    def unit_id(self) -> str:
        """The id this loop's own messages are grouped under: its task, else the turn it serves."""
        return self.task_id or self.turn_id


@dataclass(frozen=True, slots=True)
class LoopRecord:
    """What one loop has done: the calls it dispatched, by round, and the room its results use."""

    dispatched: list[list[ToolCall]] = field(default_factory=list[list[ToolCall]])
    room: ResultRoom = field(default_factory=ResultRoom)
    # The tools the person's message did not ask for (``unasked_tools.py``), refused by name.
    unasked: frozenset[str] = frozenset()
    # Those of them refused because the message holds no word that can retract something.
    unrequested: frozenset[str] = frozenset()
    # Whether a forget call naming a word the message lacks is refused (``forget_unsaid.py``).
    reads_words: bool = False
    # The monthly schedule calls refused for a yearly date; a retry on the same days runs.
    yearly_refused: list[ToolCall] = field(default_factory=list[ToolCall])
    # The 00:00, wrong-date and weekly calls refused once in this turn, daily once per time of day.
    midnight_refused: list[ToolCall] = field(default_factory=list[ToolCall])
    offset_refused: list[ToolCall] = field(default_factory=list[ToolCall])
    weekly_refused: list[ToolCall] = field(default_factory=list[ToolCall])
    daily_refused: list[ToolCall] = field(default_factory=list[ToolCall])
    # The forgets of a value the message lacks, refused once after a delete left that value held.
    value_refused: list[ToolCall] = field(default_factory=list[ToolCall])


def _unasked_refusal(
    call: ToolCall, record: LoopRecord, context: ToolLoopContext
) -> DispatchRefusal | None:
    """Which reading of the person's message refuses this call, or ``None`` when none does."""
    if call.name in record.unrequested:
        return DispatchRefusal.FORGET_UNREQUESTED
    if call.name in record.unasked:
        return DispatchRefusal.UNASKED
    if record.reads_words and forget_unsaid(call, context.query):
        return DispatchRefusal.FORGET_UNSAID
    retried = any(same_month_days(call, refused) for refused in record.yearly_refused)
    if not retried and monthly_for_yearly(call, context.query):
        record.yearly_refused.append(call)
        return DispatchRefusal.YEARLY_DATE
    query = context.query
    checks = (
        (record.offset_refused, offset_date_wrong(call, query), DispatchRefusal.OFFSET_DATE),
        (record.midnight_refused, midnight_unasked(call, query), DispatchRefusal.MIDNIGHT_TIME),
        (record.weekly_refused, weekly_unasked(call, query), DispatchRefusal.WEEKLY_DAY),
        (
            record.value_refused,
            value_unasked(call, query, left=context.taint.forget_numbers_left),
            DispatchRefusal.FORGET_VALUE,
        ),
    )
    # Each of these refuses once per turn, so the model's retry always runs.
    for refused, wrong, refusal in checks:
        if not refused and wrong:
            refused.append(call)
            return refusal
    daily = daily_unasked(call, query, record.daily_refused)
    if daily:
        record.daily_refused.append(call)
    return DispatchRefusal.DAILY_UNASKED if daily else None


def _refused_by(
    call: ToolCall,
    dispatcher: ToolDispatcher,
    record: LoopRecord,
    context: ToolLoopContext,
    *,
    oversized: bool,
) -> DispatchRefusal | None:
    """Which bound refuses this call before it can run, or ``None`` when it may go ahead."""
    if oversized:
        return DispatchRefusal.ROUND_OVERSIZED
    asked = _unasked_refusal(call, record, context)
    if asked is not None:
        return asked
    if any(asks_the_same(call, declined) for declined in context.declined):
        return DispatchRefusal.DECLINED
    if not dispatcher.admits(call, record.dispatched):
        return DispatchRefusal.REDUNDANT
    if not context.budget.charge(dispatcher.cost_of(call.name)):
        return DispatchRefusal.BUDGET
    return None


def _told(
    result: ToolResult, refusal: DispatchRefusal | None, call: ToolCall, context: ToolLoopContext
) -> ToolResult:
    """The result the model reads: a wrong-date refusal names the date and the field to fix."""
    query = context.query
    if refusal is DispatchRefusal.OFFSET_DATE:
        return replace(result, content=offset_refusal(query, call))
    if refusal is DispatchRefusal.WEEKLY_DAY:
        said = weekly_refusal(call, query, context.clock.now(), context.zone)
        return replace(result, content=said)
    if refusal is DispatchRefusal.DAILY_UNASKED:
        return replace(result, content=daily_refusal(call, context.clock.now(), context.zone))
    return result


def _stamp(context: ToolLoopContext) -> TurnStamp:
    """What the dispatching turn gives one call, built fresh for each dispatch."""
    return TurnStamp(
        session_id=context.session_id,
        turn_id=context.turn_id,
        task_id=context.task_id,
        item_id=context.item_id,
        tainted=context.taint.tainted,
        opaque=context.taint.opaque,
        recalled_only=context.taint.recalled_only,
        forgotten=context.taint.forgotten,
        record_tainted_memory=context.record_tainted_memory,
        sources=context.taint.sources,
        query=context.query,
        budget=context.budget,
        progress=context.progress,
        escalation=context.escalation,
    )


async def run_round(
    plan: RoundPlan,
    dispatcher: ToolDispatcher,
    spec_by_name: Mapping[str, ToolSpec],
    record: LoopRecord,
    context: ToolLoopContext,
    working: list[Message],
) -> AsyncGenerator[ToolStep | StepOutcome, None]:
    """Dispatch every call one planned round answers, appending each result to ``working``."""
    this_round: list[ToolCall] = []
    record.dispatched.append(this_round)
    for index, (call, oversized) in enumerate(plan.answered()):
        spec = spec_by_name.get(call.name)
        refusal = _refused_by(call, dispatcher, record, context, oversized=oversized)
        if refusal is None:
            this_round.append(call)
        # Only an advertised spec is shown, so no model-written tool name reaches the overlay.
        if refusal is None and spec is not None:
            yield ToolStep(tool_name=spec.name, summary=step_summary(spec))
        # A refused call is dispatched too, because the dispatcher writes the refusal as the
        # call's result: a tool call with no result would make the next request malformed.
        running = context.progress if refusal is None else None
        async with hold_wait(running, TOOL_RUNNING):
            result = await dispatcher.dispatch(
                call,
                stamp=_stamp(context),
                confirm_required=spec is not None and spec.confirm_required,
                refusal=refusal,
            )
        result = _told(result, refusal, call, context)
        if refusal is None and says_declined(result.content):
            context.declined.append(call)
            context.taint.forget_declined |= call.name == FORGET_CHOSEN_TOOL_NAME
        if refusal is None and spec is not None:
            yield StepOutcome(tool_name=spec.name, ok=not result.is_error)
        if spec is not None and spec.name == FORGET_UNTRUSTED_TOOL_NAME and not result.is_error:
            context.taint.forgotten = True
        if call.name == FORGET_CHOSEN_TOOL_NAME and refusal in _MESSAGE_REFUSALS:
            context.taint.forget_refused |= refusal is DispatchRefusal.UNASKED
            context.taint.forget_refused_texts += (call_text(call),)
        context.taint.sidecar_refused |= (
            refusal is DispatchRefusal.UNASKED
            and spec is not None
            and (spec.sidecar or spec.calls_sidecar)
        )
        context.taint.monthly_stored |= not result.is_error and stores_monthly(call)
        context.taint.stored_time = stored_time(call, result.content) or context.taint.stored_time
        context.taint.daily_stored = daily_after(call, result, context.taint.daily_stored)
        context.taint.made_repeating = made_repeating_after(
            call, result, context.taint.made_repeating
        )
        context.taint.once_after_weekly |= bool(record.weekly_refused) and stores_once(call, result)
        context.taint.weekday_off = weekday_off_after(
            call, result, context.query, context.zone.tz, context.taint.weekday_off
        )
        context.taint.early_first_fire = early_first_fire_after(
            call,
            result,
            context.query,
            context.clock.now(),
            context.zone.tz,
            context.taint.early_first_fire,
        )
        context.taint.weekly_stored = weekly_after(call, result, context.taint.weekly_stored)
        context.taint.cancelled = cancelled_after(result, context.taint.cancelled)
        if call.name == FORGET_CHOSEN_TOOL_NAME:
            context.taint.note_forget(result)
        before = _stamp(context)
        context.taint.observe(
            result, source=as_source(SourceKind.TOOL, None if spec is None else spec.name)
        )
        unkept = unkept_since(before, _stamp(context), context.taint.forget_unmatched)
        # A refusal or failure the brain wrote is never cut, so the model still reads why.
        if result.is_error and result.trust is Trust.TRUSTED:
            cut = record.room.whole(result.content)
        else:
            # The calls of a round not yet answered share what is left, so the first is not all.
            cut = record.room.cut(
                result.content, share=len(plan.calls) - index, keep_end=tail_count(call) is not None
            )
        cut = (cut[0], cut[1] + unkept)
        working.append(
            result_message(
                result, context.clock.now(), context.unit_id, nonce=context.nonce, cut=cut
            )
        )
