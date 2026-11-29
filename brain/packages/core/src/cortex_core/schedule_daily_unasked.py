"""Refuse a daily rule when the person's message states no repeat, naming the next one time."""

from collections.abc import Sequence
from datetime import datetime, time, timedelta

from cortex_core.schedule_daily import names_repeat
from cortex_core.schedule_day_args import has_day_selector, parse_at_time
from cortex_core.schedule_time import DisplayZone
from cortex_core.schedule_tools import SCHEDULE_TOOL_NAME
from cortex_core.tools import ToolCall

DAILY_UNASKED_MSG = (
    "REFUSED: 'at_time' with no 'on_days', 'on_month_days' or 'on_dates' repeats every day, and "
    "the person's message states no repeat, so this call was not run. For one time, call again "
    "with 'at' set to the ISO-8601 date-time the person meant and no 'at_time'."
)


def daily_unasked(call: ToolCall, query: str, refused: Sequence[ToolCall] = ()) -> bool:
    """Whether ``call`` stores a daily rule ``query`` states no repeat for, at no refused time."""
    at_time = parse_at_time(call.arguments.get("at_time"))
    return (
        call.name == SCHEDULE_TOOL_NAME
        and call.arguments.get("at_time") is not None
        and not has_day_selector(call.arguments)
        and not names_repeat(query)
        and all(parse_at_time(each.arguments.get("at_time")) != at_time for each in refused)
    )


def next_once(at_time: object, now: datetime, zone: DisplayZone) -> datetime | None:
    """The first naive wall time in ``zone`` at ``at_time`` that is still ahead of ``now``."""
    wall = parse_at_time(at_time)
    if isinstance(wall, str):
        return None
    today = datetime.combine(now.astimezone(zone.tz).date(), time(*wall))
    return today if zone.resolve_after(today, now) > now else today + timedelta(days=1)


def daily_refusal(call: ToolCall, now: datetime, zone: DisplayZone) -> str:
    """The refusal text, naming the next date-time of the call's ``at_time`` when it is known."""
    once = (
        None
        if call.arguments.get("in_zone") is not None
        else next_once(call.arguments.get("at_time"), now, zone)
    )
    if once is None:
        return DAILY_UNASKED_MSG
    return f"{DAILY_UNASKED_MSG} The next {once:%H:%M} is {once.isoformat()}."
