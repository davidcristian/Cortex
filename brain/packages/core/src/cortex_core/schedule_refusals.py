"""The schedule refusals of a call the message did not ask for, retried only after their round."""

from typing import Protocol

from cortex_core.dispatch import DispatchRefusal
from cortex_core.schedule_daily_unasked import daily_unasked
from cortex_core.schedule_midnight import midnight_unasked
from cortex_core.schedule_offset import offset_date_wrong
from cortex_core.schedule_weekly import weekly_unasked
from cortex_core.schedule_yearly import monthly_for_yearly, same_month_days
from cortex_core.tools import ToolCall


class ScheduleRefused(Protocol):
    """The schedule calls a loop refused, by refusal, and those refused in its current round."""

    @property
    def yearly_refused(self) -> list[ToolCall]: ...

    @property
    def offset_refused(self) -> list[ToolCall]: ...

    @property
    def midnight_refused(self) -> list[ToolCall]: ...

    @property
    def weekly_refused(self) -> list[ToolCall]: ...

    @property
    def daily_refused(self) -> list[ToolCall]: ...

    @property
    def round_refused(self) -> list[ToolCall]: ...


def earlier(refused: list[ToolCall], record: ScheduleRefused) -> list[ToolCall]:
    """The calls of ``refused`` refused before the current round, the only ones a call retries."""
    return [call for call in refused if all(call is not now for now in record.round_refused)]


def _refuse(
    record: ScheduleRefused, refused: list[ToolCall], call: ToolCall, refusal: DispatchRefusal
) -> DispatchRefusal:
    refused.append(call)
    record.round_refused.append(call)
    return refusal


def schedule_refusal(call: ToolCall, query: str, record: ScheduleRefused) -> DispatchRefusal | None:
    """The refusal of a schedule call ``query`` did not ask for, or ``None`` when none applies."""
    yearly = earlier(record.yearly_refused, record)
    if not any(same_month_days(call, done) for done in yearly) and monthly_for_yearly(call, query):
        return _refuse(record, record.yearly_refused, call, DispatchRefusal.YEARLY_DATE)
    checks = (
        (record.offset_refused, offset_date_wrong(call, query), DispatchRefusal.OFFSET_DATE),
        (record.midnight_refused, midnight_unasked(call, query), DispatchRefusal.MIDNIGHT_TIME),
        (record.weekly_refused, weekly_unasked(call, query), DispatchRefusal.WEEKLY_DAY),
    )
    for refused, wrong, refusal in checks:
        if wrong and not earlier(refused, record):
            return _refuse(record, refused, call, refusal)
    if daily_unasked(call, query, earlier(record.daily_refused, record)):
        return _refuse(record, record.daily_refused, call, DispatchRefusal.DAILY_UNASKED)
    return None
