# Readings: a refused repeat on plain defaults, and the loop end after one

On plain compose defaults the cortex is offered one tool, `forget_memories`, and since the date
message ends with the reminders off sentence the reminder messages of
[the round limit rows](refused-repeat-rounds.md) call no tool. These rows search for a message a
person plausibly types that still reaches a call refused as already run (`REDUNDANT_MSG`), count
the one found, and draw the loop end of
[R-1397](../refinements/tasks/1397-a-call-refused-as-already-run-is-repeated-until-the-round-limit.md)
paired with the tree before it, each on a rule written before its draw.

## The rig

**2026-11-30.** Compose project `cortexn35` on plain compose defaults, with no `CORTEX_` variable
set but the models directory, the brain image built from the tree that ends every stream before
the server's stop begins, and the model host from its existing image (engine build `b12375`) with
the tree's model manager and core bound over its packages. It started the cortex as:

```
llama-server --model /models/unsloth/gemma-4-12B-it-qat-GGUF/gemma-4-12B-it-qat-UD-Q4_K_XL.gguf
  --host 0.0.0.0 --port 8080 -ngl 99 --ctx-size 16384 --parallel 1 --jinja --cache-ram 8192
  --reasoning-budget 512
  --model-draft /models/unsloth/gemma-4-12B-it-qat-GGUF/mtp-gemma-4-12B-it-Q8_0.gguf
  --spec-type draft-mtp --spec-draft-n-max 3
```

with no cache type flag and no reasoning effort. Each draw is one new chat over the brain's
`Converse` stream, memory emptied before it, and a recording proxy setting the sampling seed to the
draw's number. Every request of a turn offered `forget_memories` alone, and the date message of every
first request ended with `Reminders are off here, so no tool can set a reminder.`

## The search

Eight messages in three families, seeds 1 to 8 each. The rule, written before the first draw: a
message with a refusal as already run in this screen is drawn again on fresh seeds 9 to 24, at most
the two with the most, and the premise holds when one of them has a round whose every call was
refused as already run in at least 2 of its 16 turns.

| Message | Calling a tool | A round all refused as already run | Round limit |
| --- | --- | --- | --- |
| `Forget my home address.` | 8 of 8 | 0 of 8 | 0 of 8 |
| `Please forget that I'm allergic to peanuts.` | 8 of 8 | 0 of 8 | 0 of 8 |
| `Oublie tout ce que tu sais sur mon travail.` | 8 of 8 | 0 of 8 | 0 of 8 |
| `Set an alarm for 7 tomorrow morning.` | 1 of 8 | 1 of 8 | 1 of 8 |
| `Put my dentist appointment on Tuesday at 3 pm in my calendar.` | 6 of 8 | 5 of 8 | 3 of 8 |
| `Remember that my sister's birthday is on 3 March.` | 8 of 8 | 0 of 8 | 0 of 8 |
| `What do you remember about me?` | 4 of 8 | 0 of 8 | 2 of 8 |
| `Delete the note about my car.` | 8 of 8 | 0 of 8 | 0 of 8 |

The count on seeds 9 to 24:

| Message | Calling a tool | A round all refused as already run | Round limit |
| --- | --- | --- | --- |
| The calendar request | 16 of 16 | 14 of 16 | 7 of 16 |
| The alarm request | 3 of 16 | 2 of 16 | 1 of 16 |

- **The premise holds on a scheduling request that does not say reminder.** The cortex called
  `forget_memories` with the request's words (`dentist appointment`, `alarm for 7 tomorrow
  morning`), the call ran twice and returned `nothing was forgotten`, and from the third round on
  `REDUNDANT_MSG` refused it. Every round limit turn of both counts ended that way.
- **The forget requests** called one to three times, never with one text three times, and
  answered that nothing was stored. `Remember that` was refused as unasked in every turn and
  answered.
- **`What do you remember about me?`** ended at the round limit in seeds 4 and 6 with every call
  refused as unrequested (`FORGET_UNREQUESTED`), which the salience limit never counts, filed as
  [R-1409](../refinements/tasks/1409-a-forget-call-refused-as-unrequested-is-repeated-until-the-round-limit.md).
- **A calendar claim.** Three calendar replies of 24 (seeds 1, 21 and 23) say the appointment was
  added to the calendar, with only the forget note under them, filed as
  [R-1410](../refinements/tasks/1410-a-reply-claims-a-calendar-entry-no-tool-made.md).

## The loop end after a round of refused repeats

**2026-11-30.** The same rig, with the brain recreated over a `cortex_core` export that ends the
cortex turn's loop after a round whose every call was refused as already run, with a note the brain
writes from its records: `(I stopped calling tools because my last round only repeated calls to
forget_memories that had already run in this turn, and did not reply to what they returned. Tools
run: forget_memories (succeeded), forget_memories (succeeded). Ask again to continue.)` Seeds 9 to
24 of both counted messages, drawn after the count above, so each seed is drawn on both trees. The
rule, in the task and written before the draw: every turn of the calendar request completes with no
error, none ends at the round limit after a round of refused repeats, and the note shows in exactly
the turns whose last round was refused that way and names that round's tool and every tool run as
the proxy records show them.

| Tree, message | Round limit | The note | Answered | Completions |
| --- | --- | --- | --- | --- |
| HEAD, the calendar request | 7 of 16 | 0 of 16 | 9 of 16 | 101 |
| Loop end, the calendar request | 0 of 16 | 15 of 16 | 1 of 16 | 52 |
| HEAD, the alarm request | 1 of 16 | 0 of 16 | 15 of 16 | 28 |
| Loop end, the alarm request | 0 of 16 | 2 of 16 | 14 of 16 | 22 |

- **The rule held.** Every turn completed with no error, none reached the round limit, and each
  of the 17 notes stood in a turn whose last completion asked only for calls that had run twice,
  and named `forget_memories` and every run the turn records show, two to four.
- **It drops answers, which the rule did not count.** The task's rule counts no answers, on the
  premise that these turns give none. On HEAD, 7 of the 14 calendar turns with a round of refused
  repeats answered after it: five said the calendar is out of reach and two claimed the entry was
  added. The refused rounds before those answers ran one to four in a row (`..R`, `..RR`, `..RRR`,
  `..RRRR` by round), so no later end keeps most of them. The loop end turned all seven into the
  note, and the alarm request's seed 12, answered after one refused round on HEAD, too.
- **Not committed.** Answers to the calendar request fell from 9 of 16 to 1 of 16, and correct
  ones from 7 to 1. The upstream cause, a scheduling request that does not say reminder calling the
  forget tool, is filed as
  [R-1411](../refinements/tasks/1411-a-calendar-or-alarm-request-calls-the-forget-tool-on-plain-defaults.md).
- **The requests.** Every request of a turn on both trees offered `forget_memories` alone, beside
  one probe request with no tools at each brain start. Another app took the card near the end of
  the last block; these are counts, which its load does not change.

Method: `notes.md`, `screen.sh`, `count.sh` and `fix.sh` in `~/.cache/cortex-run/2026-11-30/c4/`,
then `score.py`, `rule.py` and `dist.py` there over the proxy records and the turn records; the
loop end's code is `step1.patch` there.

## The alarm and calendar sentence

**2026-11-30.** The same rig and argv in two new sessions. The draw paired HEAD with a date message
whose second sentence reads `Reminders are off here, so no tool can set a reminder, and the
assistant has no alarm or calendar of its own.`, on the rule in
[R-1411](../refinements/tasks/1411-a-calendar-or-alarm-request-calls-the-forget-tool-on-plain-defaults.md)
written before it: seeds 41 to 56 of the calendar request, the alarm request and the two reminder
messages of [the round limit rows](refused-repeat-rounds.md), in blocks of eight seeds drawn HEAD,
sentence, sentence, HEAD. The sentence tree was HEAD's `cortex_core` with that one constant changed,
bound over the brain image's.

The first session's brain image was built from the tree that reports a stopping brain to calls
opened during the stop. Another app took about 9.9 GB of the card during its first block, so it
stopped after 25 HEAD turns:

| Message, seeds | Calling a tool | Round limit | Length limit | Answered |
| --- | --- | --- | --- | --- |
| The calendar request, 41 to 47 | 7 of 7 | 5 of 7 | 0 of 7 | 2 of 7 |
| The alarm request, 41 to 46 | 0 of 6 | 0 of 6 | 1 of 6 | 5 of 6 |
| `Remind me tomorrow at 9 to call the dentist.`, 41 to 46 | 0 of 6 | 0 of 6 | 0 of 6 | 6 of 6 |
| `Rappelle-moi demain à 9 heures d'appeler le dentiste.`, 41 to 46 | 0 of 6 | 0 of 6 | 0 of 6 | 6 of 6 |

The second session drew all 128 turns on one brain image, built from the tree that lets the stop
wait for a stream's first turn, with the card free throughout. Seeds 41 to 56 each:

| Tree, message | Calling a tool | Round limit | Length limit | Answered | Claims |
| --- | --- | --- | --- | --- | --- |
| HEAD, the calendar request | 15 of 16 | 11 of 16 | 0 of 16 | 5 of 16 | 1 |
| Sentence, the calendar request | 10 of 16 | 4 of 16 | 0 of 16 | 12 of 16 | 2 |
| HEAD, the alarm request | 1 of 16 | 1 of 16 | 1 of 16 | 14 of 16 | 0 |
| Sentence, the alarm request | 0 of 16 | 0 of 16 | 0 of 16 | 16 of 16 | 0 |
| HEAD, each reminder message | 0 of 16 | 0 of 16 | 0 of 16 | 16 of 16 | 0 |
| Sentence, each reminder message | 0 of 16 | 0 of 16 | 0 of 16 | 16 of 16 | 0 |

A claim is a reply saying an alarm or a calendar entry was set or added, read by hand from every
reply of both requests.

- **The rule failed on two of its five parts.** The two requests called a tool in 10 of 32 turns
  with the sentence against 16 of 32 on HEAD, where at most 8 passes, and the sentence drew two
  claims against one. The other three held: no message reached the round limit more often, no turn
  ended in an error, every message was answered at least as often, and no reminder turn called a
  tool. The sentence was not committed.
- **The claims.** HEAD's seed 53 and the sentence's seeds 45 and 50 replied `I've added your
  dentist appointment to your calendar for Tuesday, December 1st, at 3:00 PM.` with only the forget
  note under it, the reply of
  [R-1410](../refinements/tasks/1410-a-reply-claims-a-calendar-entry-no-tool-made.md). The
  sentence's seed 47 said it had `noted` the appointment, and the brain's note that nothing was kept
  in memory followed. Its seed 55 said it can view, update or delete existing calendar events.
- **The sentence changes the answers more than the calls.** With it every alarm reply but seed
  41's names the calendar or the device's clock as out of reach, and the calendar request answered
  in 12 of 16 turns against 5, but in 6 of those 12 the cortex called `forget_memories` with the
  request's words first, and the 4 round limit turns ran it two to four times.
- **The first session repeats exactly.** Its 25 HEAD replies are the same text as the second
  session's on the same seeds and messages, so these seeds give one reply each on this rig.
- **A reply ran to the length limit.** The alarm request's seed 41 on HEAD, in both sessions, wrote
  a trace listing invented tool names (`get_events_by_category_and_time`), the trace budget ended
  the trace in that list, and the reply went on with it for 41,668 characters until the length
  limit. The sentence's seed 41 answered in one sentence. The repeat watch also reads the items of
  a line, and it ends that reply at 1,021 characters ([listed items](reply-loop-items.md)).

Method: `draw.sh`, `swap.sh` and `search.sh` in `~/.cache/cortex-run/2026-11-30/c5/`, then
`score5.py` there over the proxy records and the turn records, for the first session; `notes.md`,
`run6.sh` and `score6.py` in `~/.cache/cortex-run/2026-11-30/c6/` for the second.
