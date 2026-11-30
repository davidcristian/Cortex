# A trace cut by its budget inside a list goes on as the reply

**Status:** open, actionable
**Area:** inference
**Origin:** [ADR-0049](../../adr/ADR-0049-thinking-switch-and-trace-budget.md)
**Verified:** 2026-11-30

On plain compose defaults the cortex's trace is bounded at 512 tokens (`--reasoning-budget 512`).
On 2026-11-30 `Set an alarm for 7 tomorrow morning.` drew, on seed 41 with memory empty, a trace
that began to list tools the request does not offer (`add_event`, `get_events`, then
`get_events_by_category_and_time` and longer names). The budget ended the trace inside that list,
and the reply went on with the same list for 41,668 characters until the length limit, so the turn
showed the list, the length note and the reminders off note
([readings](../../readings/refused-repeat-stop.md#the-alarm-and-calendar-sentence)). It is 1 of the
153 turns drawn on that rig tonight: none of the 128 turns of the plain defaults search and the
loop end draw reached the length limit.

## What the code and the records show

- **The cut can be read, but it is not the defect.** The stream marks no forced end: the delta
  before the reply is an ordinary `reasoning_content` delta, and the last chunk's `timings` count
  the trace and the reply together. On engine build `b12375` a delta held one token (seed 41
  streamed 15,844 deltas for 15,846 tokens). Of the six HEAD alarm traces of that draw, the three
  that reached the budget (seeds 41, 43 and 45) each had 511 reasoning deltas, against 119 to 336
  for the other three. Seeds 43 and 45 were cut in the middle of a sentence and still answered in one sentence.
  Only seed 41's reply began inside the trace: the trace's last two deltas were `get` and `_`, and
  so were the reply's first two.
- **The reply ran on because the repeat watch never saw a line end.** `RepeatWatch`
  (`repeat_watch.py`) reads only lines ended by a newline and keeps the rest as an unread partial
  line. The 41,668 characters were one line: 903 names separated by `, `, 14 of them distinct, and
  from the ninth name on one block of five names repeated. Three back to back copies of that block
  were complete after 973 characters. Any loop on one line runs to the length limit this way,
  whatever starts it.
- **So the remedy is in the watch, and the 512 default stays.** A bound on the reply after a trace
  at its budget needs the model host's budget in the brain and a token count per delta the engine
  does not promise; an engine repetition setting changes the sampling of every reply. The watch
  reads only the text the person sees and already ends a reply with `REPEATED_LINE_NOTE`.

## What to do

1. Write near-miss tests first (a list the message asks for three times, a list of distinct
   names, a table row, a number series), then let `RepeatWatch` also read the unfinished line as
   items separated by `, `, ending the reply when a block of one to five items comes back to back
   as many times as a block of lines must, under the same 20 character, letter and message word
   rules.
2. The rule, written 2026-11-30 before any replay or draw. It ships when all of these hold:
   - replayed in the recorded chunks, the item watch ends seed 41's reply within its first 1,200
     characters, and ends no other reply of the turn records of the 2026-11-30 run (`c4`, `c5` and
     `c6` in `~/.cache/cortex-run/2026-11-30/`) that HEAD's watch let finish;
   - drawn live on seeds 57 to 88 of the alarm request on plain defaults, HEAD and the item watch
     paired in blocks of eight seeds (HEAD, watch, watch, HEAD), the item watch has no more turns
     at the length limit than HEAD, at least as many answers, no error, and every repeat note it
     adds stands on a reply whose last items repeat one block.

   When HEAD's 32 turns hold no turn at the length limit, the live rows decide nothing and the
   replay decides alone.

## History

- 2026-11-30: filed from the stopped draw of the alarm and calendar sentence
  ([R-1411](1411-a-calendar-or-alarm-request-calls-the-forget-tool-on-plain-defaults.md)).
- 2026-11-30: read the engine's stream and the watch against the records, as above, and wrote the
  rule. In the full draw of the sentence, HEAD's seed 41 of the alarm request drew the same
  41,668 character reply again, and none of the other 63 alarm and calendar turns reached the
  length limit ([readings](../../readings/refused-repeat-stop.md#the-alarm-and-calendar-sentence)).
