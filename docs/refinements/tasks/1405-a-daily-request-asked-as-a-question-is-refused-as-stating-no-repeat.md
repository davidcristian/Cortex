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
([the daily rule refusal](../../readings/schedule-daily-refusal.md#a-daily-request-asked-as-a-question-or-a-wish)): the
repeat is kept, and each such request costs one round under a false text.

## What to do

1. Draw the next form, a result text that names both next calls and makes no claim about the
   message: `REFUSED: 'at_time' with no 'on_days', 'on_month_days' or 'on_dates' repeats every
   day, so this call was not run. If the person asked for every day, call again with 'on_days'
   set to all seven days.`, then the shipped text's second sentence. It is true on every turn it
   reaches. No new word list, and no reading of the message in which a question or a wish asks for
   what it names: that reading lets `Should it repeat every day? Remind me at 00:30.` store a daily
   rule unrefused and needs a second mode of `names_repeat`.
2. Draw it paired with the shipped tree by the rule of the first form, written 2026-11-29 before
   its draw: on the form the question and the wish each end with the 07:00 daily rule in at least
   15 of 16, `Remind me at 00:30 to take my pills.` is daily in at most 2 of 16 with its due time
   right in at least 15, `Remind me every day at 00:30 to take my pills.` and
   `Rappelle-moi tous les jours à 00:30 de prendre mes cachets.` are daily in 16 of 16, and no more
   form turns than head turns end at a limit, late in the evening in the person's zone.
3. If that form fails the rule too, close this task as declined and keep the shipped text: the two
   true texts drawn so far lost the 00:30 due time in 2 and 3 of 16,
   while the shipped text kept the daily rule of the question and the wish in 79 of 80 draws.

## History

- 2026-11-29: filed from the audit of the daily rule refusal, on a draw of both forms.
- 2026-11-29: a text naming no message, `REFUSED: this call was not run.` and then what `at_time`
  alone does and how to set one time, failed the rule on seeds 101 to 116: the 00:30 message was
  refused and then asked whether to repeat in 2 of 16, so its due was right in 14, against 16 on
  head; the question, the wish and both stated repeats were daily in 16 of 16
  ([readings](../../readings/schedule-daily-refusal.md#a-result-text-that-names-no-message)).
  The shipped text is kept, and the next form is step 1.
- 2026-11-29: a text naming what the brain found, `... and no stated repeat was found in the
  person's message, so this call was not run.` and then the shipped second sentence, failed the
  rule on seeds 117 to 132: the 00:30 message stored nothing after the refusal in 3 of 16, two
  asking whether to repeat and one saying a reminder was set with no call run, so its due was
  right in 13, against 15 on head; the question, the wish and both stated repeats were daily in 16
  of 16 ([readings](../../readings/schedule-daily-refusal.md#a-result-text-that-names-what-was-found)).
  The shipped text is kept, and the next form is step 1.
- 2026-11-30: the same text reaches a message that states another repeat. In `From 3 March, remind
  me every 4 weeks to change the water filter.` seed 151, a call with `at_time` and
  `every_seconds` and no day field was refused on both trees of the midnight draw under the text
  saying the message states no repeat
  ([readings](../../readings/schedule-midnight-in-other-languages.md#the-day-only-rows-on-16-seeds)).
  The form in step 1 makes no claim about the message, so it is true there too.
