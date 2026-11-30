# Readings: a reply that loops on one line of listed items

`RepeatWatch`, the repeated block check of [reply loop](reply-loop.md#the-fifth-rule), read only
lines ended by a newline. On 2026-11-30 the alarm request `Set an alarm for 7 tomorrow morning.`
drew, on seed 41 with plain compose defaults, a trace that listed tool names the request does not
offer. The trace budget (`--reasoning-budget 512`) ended the trace inside that list, and the reply
went on with it: 41,668 characters on one line, 903 names separated by `, `, 14 of them distinct,
and from the ninth name on one block of five names repeated, until the length limit
([the alarm and calendar sentence](refused-repeat-stop.md#the-alarm-and-calendar-sentence)). This
record holds the rule for reading the items of a line, written before its replay and draw, and
both results.

## What the stream shows

The stream marks no forced end of the trace. The delta before the reply is an ordinary
`reasoning_content` delta, and the last chunk's `timings` count the trace and the reply together.
On engine build `b12375` a delta holds about one token: seed 41 streamed 511 trace deltas and
15,331 reply deltas for 15,846 tokens. Of the six HEAD alarm traces of the sentence draw's first
session, the three that reached the budget (seeds 41, 43 and 45) each had 511 trace deltas,
against 119 to 336 for the other three. Seeds 43 and 45 were cut in the middle of a sentence and
still answered in one sentence. Only seed 41's reply began inside the trace: the trace's last two
deltas were `get` and `_`, and so were the reply's first two. Its 23rd name, at 1,018 characters,
completed the third back to back copy of the repeated block.

A bound on the reply after a trace at its budget would need the model host's budget in the brain
and a token count per delta the engine does not promise, and an engine repetition setting changes
the sampling of every reply, so the remedy is in the watch, which reads only the text the person
sees.

## The rule

Written 2026-11-30, before any replay or draw. The watch also reads the unfinished line as items
separated by `, `, and ends the reply when a block of one to five items comes back to back as many
times as a block of lines must, under the same 20 character, letter and message word rules. It
ships when all of these hold:

- replayed in the recorded chunks, it ends seed 41's reply within its first 1,200 characters, and
  ends no other reply of the turn records of the 2026-11-30 run that HEAD's watch let finish;
- drawn live on seeds 57 to 88 of the alarm request on plain defaults, HEAD and the item watch
  paired in blocks of eight seeds (HEAD, watch, watch, HEAD), the item watch has no more turns at
  the length limit than HEAD, at least as many answers, no error, and every repeat note it adds
  stands on a reply whose last items repeat one block.

When HEAD's 32 turns hold no turn at the length limit, the live rows decide nothing and the replay
decides alone.

## The replay

**2026-11-30.** The turn records of the three draws on that rig: the refused repeat search with
its loop end draw (128 turns) and both sessions of the alarm and calendar sentence (25 and 128
turns), 281 turns and 710 cortex completions. The proxy recorded each completion's stream, and its
content deltas were fed in order to HEAD's watch and to the item watch, one new watch per
completion as the brain starts one at each tool call, built on the turn's message.

- HEAD's watch ended none of the 710.
- The item watch ended two: HEAD's seed 41 of the alarm request in both sessions, each at 1,021
  characters of its 41,668, in the delta that completes the separator after the 23rd name.
- It ended no other completion. The replay passes.

## The live rows

**2026-11-30.** The cortex on plain compose defaults: the argv the model host wrote names
`unsloth/gemma-4-12B-it-qat-GGUF/gemma-4-12B-it-qat-UD-Q4_K_XL.gguf`, `--ctx-size 16384`, no cache
type flag, the MTP drafter at `--spec-draft-n-max 3` and `--reasoning-budget 512`, on engine build
`b12375`. Memory was empty before each turn, each turn was a new chat, and the card was free
throughout. Both trees were the brain image's packages with
`cortex_core` bound over them, HEAD's or the item watch's, and the brain was recreated at each
block. The alarm request on seeds 57 to 88 each:

| Tree | Length limit | Round limit | Repeat note | Error | Answered |
| --- | --- | --- | --- | --- | --- |
| HEAD | 0 of 32 | 2 of 32 | 0 of 32 | 0 of 32 | 30 of 32 |
| Item watch | 0 of 32 | 2 of 32 | 0 of 32 | 0 of 32 | 30 of 32 |

An answer is a reply with text and no error, length note, rounds note or repeat note. The two
round limit turns, seeds 60 and 88 on both trees, called `forget_memories`.

- **The live rows decide nothing.** HEAD's 32 turns hold no turn at the length limit, so by the
  rule the replay decides alone, and it passed. The item watch broke none of the live parts
  either: no error, as many answers, and no repeat note.
- **The trees gave the same replies.** 31 of the 32 seeds wrote the same reply on both trees, the
  longest 672 characters. Seed 57, the first turn after the stack started, answered on both in
  other words.

Method: `replay.py` (with `head_watch.py`, HEAD's `repeat_watch.py`), then `notes.md`, `draw.sh`,
`swap.sh`, `search.sh` and `score.py` in `~/.cache/cortex-run/2026-11-30/c7/`; the argv is in
`logs/up-A.txt` there.
