# A daily request asked as a question is refused as stating no repeat

**Status:** open, actionable
**Area:** scheduling
**Origin:** [ADR-0065](../../adr/ADR-0065-wall-clock-schedule-times.md)
**Verified:** 2026-11-29

`daily_unasked` (`schedule_daily_unasked.py`) reads the person's message with `names_repeat`, the
reader `schedule_daily.py` applies to replies. That reader reads no repeat in a sentence holding a
`?` or a word of choice such as `can`, `could`, `want` or `like`, which in a reply marks an offer
and in a person's message is the usual way to ask. So `Can you remind me every day at 7 to take my
pills?` and `I want a reminder every morning at 7 to stretch.` are refused once, under a result
text saying the message states no repeat. On 2026-11-29 both were refused in 8 of 8 and the retry
stored the daily rule in 8 of 8
([the daily rule refusal](../../readings/today-in-the-request.md#the-daily-rule-refusal)): the
repeat is kept, and each such request costs one round under a false text.

## What to do

1. Design a remedy whose result text is true on every turn it reaches, or a reading of the
   person's message in which a question or a wish asks for what it names. The safe direction is
   the time and the one-time item the message names, with a stated repeat kept. No new word list.
2. Write the rule here, then draw the remedy paired with the shipped tree on the two messages
   above and on `Remind me at 00:30 to take my pills.`, which must stay daily in at most 2 of 16.

## History

- 2026-11-29: filed from the audit of the daily rule refusal, on a draw of both forms.
