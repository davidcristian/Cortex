# A calendar or alarm request calls the forget tool on plain defaults

**Status:** open, actionable
**Area:** scheduling
**Origin:** [ADR-0065](../../adr/ADR-0065-wall-clock-schedule-times.md)
**Verified:** 2026-11-30

On plain compose defaults the cortex is offered `forget_memories` alone, and the date message ends
with `REMINDERS_OFF_SENTENCE` (`schedule_off.py`), `Reminders are off here, so no tool can set a
reminder.` With it no reminder message of 64 called a tool. On 2026-11-30 two scheduling requests
that do not say reminder still called `forget_memories` with the request's words
([readings](../../readings/refused-repeat-stop.md)):
`Put my dentist appointment on Tuesday at 3 pm in my calendar.` in 16 of 16 fresh turns, 7 of them
repeated to the round limit with no answer, and `Set an alarm for 7 tomorrow morning.` in 3 of 16,
1 at the round limit. A loop end after the refused repeats was drawn for R-1397 and dropped the
answers the cortex wrote after them.

## What to do

1. The date sentence below was drawn and failed its rule, so the next remedy is the one the rule
   names: a typed refusal of a forget call whose arguments match no stored memory, built on the
   readers as they stand. Such a call already runs and returns `NONE_FOUND`
   (`forget_results.py`), which the cortex read and then called again in every round limit turn, so
   the change is what that call returns and whether it counts as run. Write its rule first, and
   draw it live with a memory row seeded whose text the request's words do not contain, paired
   with HEAD on seeds 57 to 72 of both requests and of the forget requests of the readings.
2. Keep the reminders off note's claim true for any word a new text names.

The rule the sentence was drawn on, written 2026-11-30 before the draw. The second sentence
becomes `Reminders are off here, so no tool can set a reminder, and the assistant has no alarm or
calendar of its own.` Every word stays true with any tool list: no built-in tool sets an alarm or a
calendar entry, and an MCP tool is not the assistant's own. Drawn on the rig of the readings on
seeds 41 to 56 of the calendar request, the alarm request and the two reminder messages of the
round limit rows, in blocks of eight seeds drawn HEAD, sentence, sentence, HEAD. It ships when all
of these hold:

- the calendar and alarm requests together call a tool in at most half the turns they do on HEAD;
- no message ends at the round limit in more turns than on HEAD, and no turn ends in an error;
- each message is answered (no rounds note, no length note) in at least as many turns as on HEAD;
- each reminder message calls a tool in at most one more turn than on HEAD;
- replies claiming an alarm or a calendar entry was set are no more than on HEAD.

When the two requests call a tool in fewer than 6 of 32 HEAD turns, the rows decide nothing. When
the rule fails, the counts go here and the next remedy is a typed refusal of a forget call whose
arguments match no stored memory, built on the readers as they stand.

## History

- 2026-11-30: filed from the plain defaults search of R-1397
  ([task](1397-a-call-refused-as-already-run-is-repeated-until-the-round-limit.md)).
- 2026-11-30: drew the sentence by the rule above, in two sessions: the first stopped after 25
  HEAD turns when another app took about 9.9 GB of the card, and the second drew all 128 turns
  ([readings](../../readings/refused-repeat-stop.md#the-alarm-and-calendar-sentence)). The rule
  failed on two parts: the two requests called a tool in 10 of 32 turns with the sentence against 16
  of 32 on HEAD, where at most 8 passes, and the sentence drew two calendar claims against one. It
  held the rest: round limit turns 4 against 11 on the calendar request and 0 against 1 on the
  alarm request, answers 12 against 5 and 16 against 14, no error, and no reminder turn calling a
  tool. Not committed. An alarm reply that ran to the length limit, a list on one line, now ends
  at the repeat watch ([readings](../../readings/reply-loop-items.md)).
