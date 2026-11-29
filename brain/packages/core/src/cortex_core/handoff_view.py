"""What the deep model reads of a handoff: the turn so far, ending with a message to it."""

from collections.abc import Sequence
from dataclasses import replace

from cortex_core.conversation import Message, Role, ToolRun
from cortex_core.escalate import ESCALATION_QUEUED_MSG
from cortex_core.handoff import HandoffRecord
from cortex_core.schedule_daily_unasked import DAILY_UNASKED_MSG
from cortex_core.schedule_midnight import MIDNIGHT_TIME_MSG
from cortex_core.schedule_offset import OFFSET_DATE_MSG
from cortex_core.schedule_weekly import WEEKLY_DAY_MSG
from cortex_core.schedule_yearly import YEARLY_DATE_MSG
from cortex_core.tools import ToolCall
from cortex_core.untrusted import says_declined

HANDOFF_TAKEN_MSG = (
    "The handoff is done: you are the deep model, and this task is now yours. The brief the "
    "assistant wrote for you: {brief}\nAnswer the user's request now, in full. The user has "
    "already been told about the handoff, so do not describe it again."
)


def deep_history(history: Sequence[Message], record: HandoffRecord) -> list[Message]:
    """The stored history without the cortex's reply to this turn, written after the tail."""
    return [
        message
        for message in history
        if message.role is not Role.ASSISTANT or message.turn_id != record.handoff_id
    ]


def cortex_runs(history: Sequence[Message], record: HandoffRecord) -> tuple[ToolRun, ...]:
    """The tool runs the cortex's reply to this turn made before it handed the turn off."""
    return tuple(
        run
        for message in history
        if message.role is Role.ASSISTANT and message.turn_id == record.handoff_id
        for run in message.runs
    )


def declined_calls(record: HandoffRecord) -> list[ToolCall]:
    """The calls the person pressed Deny on before the handoff, read from the tail's results."""
    declined = {message.tool_call_id for message in record.loop_tail if says_declined(message.text)}
    return [
        call for message in record.loop_tail for call in message.tool_calls if call.id in declined
    ]


def _refused_calls(record: HandoffRecord, refusal: str) -> list[ToolCall]:
    """The calls in the tail whose result starts with ``refusal``, read by id."""
    refused = {
        message.tool_call_id for message in record.loop_tail if message.text.startswith(refusal)
    }
    return [
        call for message in record.loop_tail for call in message.tool_calls if call.id in refused
    ]


def yearly_refused_calls(record: HandoffRecord) -> list[ToolCall]:
    """The monthly schedule calls refused for a yearly date before the handoff, from the tail."""
    return _refused_calls(record, YEARLY_DATE_MSG)


def midnight_refused_calls(record: HandoffRecord) -> list[ToolCall]:
    """The schedule calls refused for an unasked 00:00 before the handoff, from the tail."""
    return _refused_calls(record, MIDNIGHT_TIME_MSG)


def weekly_refused_calls(record: HandoffRecord) -> list[ToolCall]:
    """The schedule calls refused for an unasked weekly rule before the handoff, from the tail."""
    return _refused_calls(record, WEEKLY_DAY_MSG)


def daily_refused_calls(record: HandoffRecord) -> list[ToolCall]:
    """The schedule calls refused for an unstated daily repeat before the handoff, from the tail."""
    return _refused_calls(record, DAILY_UNASKED_MSG)


def offset_refused_calls(record: HandoffRecord) -> list[ToolCall]:
    """The schedule calls refused for a wrong date before a yearly one, from the tail."""
    return _refused_calls(record, OFFSET_DATE_MSG)


def deep_tail(record: HandoffRecord) -> tuple[Message, ...]:
    """The record's tail, with the escalation's result addressed to the deep model."""
    taken = HANDOFF_TAKEN_MSG.format(brief=record.brief)
    return tuple(
        replace(message, text=taken) if message.text == ESCALATION_QUEUED_MSG else message
        for message in record.loop_tail
    )
