# brain/packages/core: tools and schedules

Part of [`cortex_core`](brain-core.md), which holds the shared values, the public surface rule and
the package invariants. This document covers what a model can ask for: the tool values and ports,
the dispatcher, the tool loop, the registry combinators, the built-in tools, and the schedules
three of those tools write into. The turn itself is in [brain-core-turn.md](brain-core-turn.md); a
spawned subtask or a model swap is in [brain-core-residency.md](brain-core-residency.md).

## Tool values

- `ToolSpec(name, description, parameters, confirm_required=False, private_arguments=False, sidecar=False, calls_sidecar=False)` is what a tool
  advertises. `parameters` is the JSON Schema the model fills, never interpreted here; `confirm_required` marks
  an action that needs confirmation, `private_arguments` arguments the audit and a handoff record's loop tail keep only as `<redacted>` (the record keeps the text of a forget call refused as unasked, as unrequested or for words the message lacks, which deleted nothing, in `forget_refused_texts`), `sidecar` a tool an MCP sidecar serves, and `calls_sidecar` a tool that calls sidecar tools itself, which `spawn_subagents` sets when subagents have tools.
- `ToolCall(id, name, arguments, stamp=UNSTAMPED)` is a model's request to run one tool; `id`
  matches it to its `ToolResult`. The dispatcher overwrites `stamp` at dispatch time, so a stamp
  the model wrote never reaches a tool (ADR-0018, ADR-0027).
- `ToolResult(call_id, content, is_error=False, trust=UNTRUSTED, source=None, images=(), matched_nothing=False)` is the
  outcome fed back to the model. `source` is what the result declared for its own content, and
  `images` (ADR-0029) travel beside `content`, which alone is audited, scanned and fenced. `matched_nothing` says the call ran and found nothing its arguments name, and `was_once` says an `edit_scheduled` call that ran found a one-time item. `cancelled` is the stored text of the item a `cancel_scheduled` call deleted, or its id when the text cannot be read or came from untrusted content.
- `TurnStamp(session_id, turn_id, task_id, item_id, tainted, opaque, recalled_only, forgotten,
  record_tainted_memory, sources, query, budget, progress, escalation)` is what the dispatching turn gives the call (ADR-0027), `opaque` copied from the `TaintLedger` (the turn holds a picture) and `record_tainted_memory` from the turn's `TurnCapabilities` through `ToolLoopContext`; `live_taint` is
  `tainted and not recalled_only` (ADR-0019 decision 8). The four ids are the work the call was
  made for, `""` when none (ADR-0009 decision 16). `query` is the person's message, `""` outside a turn loop. Equality skips the three live handles.
- `ToolInvocation(name, arguments, ok, detail, at, trust, call_id, session_id, turn_id, task_id,
  item_id)` is one audit record, keeping the stamp's four ids and never the stamp itself, since a
  record that outlives its process must contain no live handle.

## Ports

- `ToolRegistry` provides `describe_tools()` and `invoke(call)`. An unknown tool or a transport
  failure raises `ToolError` (`ToolNotFoundError` for the name), and the dispatcher, not the
  registry, turns that into an error result. Two obligations are checked by the shared contract in
  `packages/tools/tests/registry_contract.py`: a listing is read at the call and never remembered,
  and a name an implementation does not serve never comes back as a success. Fake: `InMemoryToolRegistry`; real adapter: `cortex_tools`.
- `ToolAuditSink` provides `record(invocation)` for every dispatched call. Fake: `RecordingAuditSink`.
- `Confirmer` provides `confirm(request) -> ConfirmAnswer` (ADR-0013: `APPROVED`, `DECLINED`,
  `EXPIRED` or `UNANSWERED`) over a `ConfirmationRequest(tool_name, arguments, reason)`: the user's decision,
  never the model's, and a missing confirmer is `UNANSWERED`. Real adapter: `RpcConfirmer` (ADR-0022).
- `ProgressSink` (`progress.py`, ADR-0010 decision 13) is the side channel for progress a
  suspended turn cannot yield itself. `emit(event)` sends a `ToolActivity` or `StatusUpdate`, best
  effort. `hold(wait, *, announce=True)` records what the turn waits on, innermost first, in
  `TurnWaits` (`waits.py`), sends each change but `thinking` as a status, and `CLEARED` once none
  or `thinking` is left (ADR-0069). Fake: `RecordingProgressSink`; list: `progress_contract.py`.

## Dispatching one call

`ToolDispatcher(registry, audit, clock, *, confirmer=None, policy=DEFAULT_DISPATCH_POLICY)` is the turn's tool
gateway and its capability check (ADR-0009, ADR-0013). `dispatch(call, *, stamp=UNSTAMPED,
confirm_required=False, refusal=None)` runs the call through the registry, writes exactly one `ToolInvocation`
to the audit sink, and returns a `ToolResult`; a `ToolError` becomes a `TRUSTED` `is_error` result, the
brain's own text, which neither fences nor taints. A call a Stop cancels is audited as an error,
`CANCELLED_MSG`, before the cancel goes on. `cost_of(name)` and `admits(call, dispatched)` report what a call
spends and whether it is worth running. The dispatcher is stateless; the loop drives it and keeps the history.

- `refusal` (a `DispatchRefusal`) says the call must not run: `BUDGET` when the dispatch allowance
  is spent, `DECLINED` for a call identical to one the person declined in this turn (`ToolLoopContext.declined`,
  read from the tail after a handoff, where a `<redacted>` value equals no real value), `REDUNDANT` for a repeat the salience policy recognized, or
  `ROUND_OVERSIZED` for a truncated round's overflow slot, `FORGET_UNREQUESTED` for a tool in `LoopRecord.unrequested`, `FORGET_UNSAID` for every forget call whose text holds a word the person's message lacks, on a turn `LoopRecord.reads_words` marks (`forget_unsaid.py`), with no result note, `UNASKED` for any other tool in `LoopRecord.unasked`, or `YEARLY_DATE` for a `schedule_task` call with `on_month_days` when `names_yearly_date` (`schedule_yearly.py`) reads a yearly event, a day of a named month and no month word in the person's message, and none of the call's days is an ordinal, in digits or a word after "the" or "every", the message names with no month (`bare_days`); a later call on the days of a refused one runs, in the deep phase too, which reads the calls refused before a handoff from its record's tail (`yearly_refused_calls`), or `MIDNIGHT_TIME` for a `schedule_task` or `edit_scheduled` call whose `at_time` or `at` time of day is 00:00 when `names_midnight` (`schedule_midnight.py`) finds no midnight, 0:00, 00:00 or 12 am in the person's message; its result says no midnight was found in the message and that the same call made again in the next reply is not refused for its time; it is refused once per turn and the next such call runs, in the deep phase too (`midnight_refused_calls`), or `WEEKLY_DAY` for a `schedule_task` call with `on_days` when `names_one_weekday` (`schedule_weekly.py`) reads exactly one weekday in the person's message, in one of five languages, and no word that may ask for a repeat or a change (`every`, `Tuesdays`, `Tuesday mornings`, `forever`, `chaque`, `un mardi sur deux`, `le mardi`, `jeden`, `dienstags`, `cada`, `los martes`, `fiecare`, `marțea`, `move`, `instead` and the like); the result the model reads (`weekly_refusal`) adds "The next Thursday is 2026-11-12.", the first date of that weekday in `ToolLoopContext.zone` (the person's display zone, which `StreamEngines` sets from `CORTEX_SCHEDULE_TZ` through `TurnCapabilities.zone` for both phases) on which the call's `at_time` is still ahead of the clock (today only while an `at` at that time would be ahead, else a week on), and no date when `at_time` is unreadable; it is refused once per turn and the next such call runs, in the deep phase too (`weekly_refused_calls`), and a one-time item the turn stores after it gets `ONCE_STORED_NOTE` under the reply ([brain-core-turn.md](brain-core-turn.md)), or `DAILY_UNASKED` for a `schedule_task` call with `at_time` and no day selector when `names_repeat` (`schedule_daily.py`) reads no repeat stated in the person's message (`daily_unasked`, `schedule_daily_unasked.py`); the result the model reads (`daily_refusal`) adds "The next 00:30 is 2026-11-29T00:30:00.", the first wall time at that `at_time` in `ToolLoopContext.zone` still ahead of the clock, and nothing when the call names `in_zone` or an unreadable `at_time`; it is refused once per `at_time` in a turn, so a second time of day is refused too, and the next such call at a refused time runs, in the deep phase too (`daily_refused_calls`), so a repeat the reader misses, such as one asked as a question, costs a round and keeps its repeat, or `OFFSET_DATE` for a `schedule_task` call with `on_dates` or a one-time ISO `at` when `wanted_dates` (`schedule_offset.py`) reads one yearly date and one "N days before", "a week before" or "the day before" in the person's message and a stored entry is not the date that many days before the named one; the result the model reads (`offset_refusal`) names the wanted MM-DD and the field the call used (`at`, or `on_dates` with the same `at_time`), it is refused once per turn and the next such call runs, in the deep phase too (`offset_refused_calls`), or `FORGET_VALUE` for a `forget_memories` call whose text holds a value (`whole_values` or `digit_runs`) the person's message does not hold while `TaintLedger.forget_numbers_left` is set, so after a delete that left rows holding a deleted row's number (`value_unasked`, `forget_value_unasked.py`); it is refused once per loop and the next such call runs with its card (`LoopRecord.value_refused`). A schedule refusal (`schedule_refusal`, `schedule_refusals.py`) counts a call as the next such call only when the refusal it repeats was in an earlier round, so every call of one round that the refusal reads is refused (`LoopRecord.round_refused`), and the calls refused before a handoff count as earlier in the deep phase. The tool is not invoked, the member's
  message is returned, and the attempt is audited. A refusal is checked **before** the confirmation
  rule, so a flood of confirmable calls cannot reach the user as prompts.
- The confirmation rule (ADR-0013, revised by ADR-0022): a `confirm_required` call on a tainted turn is
  refused with `DENIED_MSG` (`RECALL_DENIED_MSG` when recall alone tainted it, `RECALL_FORGOTTEN_MSG`
  once `forgotten` is set), the confirmer never asked, unless its name has a record card; otherwise it
  runs only when the `Confirmer` approves, else `USER_DECLINED_MSG`, `EXPIRED_MSG` or `UNANSWERED_MSG`.

`DispatchPolicy(confirm_names=(), costs=UNIFORM_COST, salience=REPEAT_SALIENCE, confirm_reasons={}, record_cards={},
offers={}, private_names=(), notes={})` (`dispatch.py`, default `DEFAULT_DISPATCH_POLICY`) states the confirmed tools,
the prices, the salience rule, the card text (`confirm_reasons[name]` or a `RecordCard`'s `card(call)`, whose `None` runs
the call unasked), the `ToolOffer`s `withheld(session_id)` reads, the tools audited with `<redacted>` values, and the
`ResultNote`s whose `result_note` `dispatch` appends to every result their calls get, run or not, after the audit line, except a call refused as unasked and a forget that matched nothing on a message `opened_earlier` reads (`keeps_unmatched`, `forget_opened_earlier.py`) on a turn memory stores, one holding no picture (`TurnStamp.opaque`) that is untainted or has `TurnStamp.record_tainted_memory` set, since both leave the turn recorded. On a tainted turn under the default policy, or one holding a picture, memory stores nothing, so that result keeps the note. A later result whose taint or picture stops memory storing such a turn ends with `UNKEPT_SINCE_NOTE` after its fence (`unkept_since`, which the tool loop calls), and the reply's close still reads a claim (`UNKEPT_CLAIM_NOTE`).

- `RepeatSalience(limit=MAX_IDENTICAL_DISPATCHES)` (`tool_salience.py`, the default
  `REPEAT_SALIENCE`, limit 2) refuses a call identical to one already made in this round, or made
  `limit` times in this loop; `name` and `arguments` are compared, `id` and `stamp` are not.
  `ALWAYS_SALIENT` (`CORTEX_TOOLS_SALIENCE=off`) turns it off; a declined call stays refused.
- `ToolCostPolicy(costs={})` and `DispatchBudget(limit=MAX_TOOL_DISPATCHES)` (`tool_budget.py`,
  ADR-0009 decision 11) are the price list and one turn's allowance of 32. `cost_of(name)` returns
  the named positive price or `DEFAULT_TOOL_COST` (1), so under the empty `UNIFORM_COST` an
  allowance of N is N calls. `charge(cost)` spends what fits and closes the pool permanently when a
  call does not. The budget is mutable and compared by identity, because the cortex loop and every
  subagent it spawns draw on one pool, reached through the dispatch stamp, and `resume(*,
  remaining, closed)` rebuilds one from a handoff record, so a swap never refills it.

## The tool loop

`stream_tool_loop(backend, model, working, context)` (`tool_loop`) is the bounded inference and tool loop
shared by `TurnEngine` and `SubagentRunner` (ADR-0010). It is an async generator yielding assistant text
deltas, `ReasoningDelta`s (ADR-0020), a `ToolStep(tool_name, summary)` immediately before each audited
dispatch of an advertised tool, and the `StepOutcome(tool_name, ok)` that closes that step. Both fields of
a step are copied off the matched `ToolSpec`, so an unadvertised call produces no step; a tool `withheld`
from the model's list keeps its spec, so a call to it by name gets its step and card. `unasked_tools(query)` (`unasked_tools.py`) reads `ToolLoopContext.query`, which the turn engine and the deep phase set: when `asks_kept` reads the person's message as a request to remember, it names `set_volume` unless the message names the sound and `schedule_task` unless it asks for a reminder, both read in English, French, German, Spanish and Romanian, where the verb that reminds also remembers and keeps `schedule_task`, and in those four languages only on a request to remember that `asks_kept_alone` reads with no semicolon, conjunction, comma other than one before a digit, or second sentence other than a closing thanks after it, and in English not beside a clause that `actions_asked` reads as a verb and its object or a time, also after a time that comes first (`and at 9 ring me`), and neither word list reads, other than a clause opening with a forget verb (`and delete the old one`) in a message naming no time or day; those are withheld too and refused by name ([readings](../readings/side-effect-tools-on-remember.md), [second clauses](../readings/side-effect-tools-second-clause.md)). `unasked_sidecar_tools(query, specs)` names every `sidecar` or `calls_sidecar` tool on such a message unless it holds a question, a second sentence, a path with `/` or `\`, a file name, a word for a source or a question word in English or those four languages, a picture word outside a stated fact about the picture, or a word of such a tool's name; those stay listed and are refused by name, so the turn is not tainted ([readings](../readings/sidecar-tools-on-remember.md)). Both readers read an English request to store one fact as a request to remember (`_stores_a_value`): `fact_stored` (`fact_request.py`) reads the message, as in `Save my phone number 0721 555 019.`, and the fact is a statement with `is`, `are`, `was` or `were`, or its value follows `number`, `code`, `PIN`, `password`, `passcode`, `address` or `birthday`. Only the fact after the store verb is searched for a second action. Any other object of a store verb keeps every tool, since the same verb saves a file (`Save my draft 2.`, `Record my screen for 10 seconds.`; [readings](../readings/store-request-unasked-tools.md)). A message that is one question of `can`, `could`, `would` or `will you`, then `note`, `remember` or `keep in mind`, `that` and a subject (`Can you note that Anna likes plants?`) is read the same way over the words after `that`, its question mark aside; only this reader reads it, since `asks_kept` also decides what is stored ([readings](../readings/question-asking-to-note.md)). `unasked_forget(query, last_reply)` names `forget_memories` on such a message unless `asks_not_kept` reads it, it holds a word that can retract something, a negation, a question or a second sentence once any "don't forget" is taken out, it states no fact or a wish, or the chat's last reply is a question about forgetting; the tool stays listed and is refused by name, and that call does not count in `TaintLedger.name_forget`, so the turn is recorded ([readings](../readings/forget-refused-on-remember.md)). On any other message `forget_unrequested(query, earlier)` (`forget_unrequested.py`) names `forget_memories` when `asks_kept` reads the message as a request to remember in English or it asks a question (a `?` or an opening `what`, `which`, `who`, `where`, `when`, `why` or `how`) holding an English word that Dutch, Polish, Portuguese, Catalan, Romanian and the Nordic languages do not write alone (`the`, `you`, `that`, `please`), or every sentence states a fact in English (`_states_in_english`: `my`, `our`, `his`, `her` or `their`, at most six words, `is`, `are`, `was` or `were` and a value with no second clause, as in `My phone is 0721 555 019.`, since a statement can answer a question about a forget; [readings](../readings/forget-refusal-english-statement.md)), or `asks_kept_fact_other` reads it as below, and the message holds none of those retracting words (`RETRACT_WORDS`, shared with `unasked_tools.py`), no word one letter away from `forget`, `forgot`, `delete`, `remove`, `erase` or `unlearn` (`forgt`, `delte`), no negation in the five languages and no letter outside `a-z`, or, on a message `asks_kept_fact_other` reads as a request to remember one stated fact in French, German, Spanish or Romanian (it opens the message after any thanks, `que`, `dass` or `că` follows the remember verb, or a comma or colon and one statement in `STATEMENT_OTHER`'s shape do, as in `Merke dir, meine Telefonnummer ist 0721 555 019.` ([readings](../readings/forget-refusal-statement-other-languages.md)), and no second clause, sentence or obligation of the assistant such as `tu dois` or `sollst` follows), no letter outside those languages and English (every other message keeps the tool whatever its letters: any other statement, a command, `Hi`, a question in those languages or in English with none of those words, a message in Italian, Portuguese, Dutch, Catalan, Polish, Norwegian or Finnish, and any other request to remember that `asks_kept_other` reads in the four languages), and `forget_open(earlier)` (`forget_open.py`) reads no open forget in `earlier`, the last two exchanges before the turn that stored a reply as `_earlier_exchanges` in `tool_loop.py` reads them, skipping the turn's own messages: none has a run of a forget tool on its reply, a reply whose model text (`model_text` in `reply_notes.py`, which takes off each note in `REPLY_NOTES` by its own text in every language, and each wording an earlier build appended, which `EARLIER_WORDINGS` (`earlier_notes.py`) keeps when a note is reworded, while a note in neither list stays as text the model wrote; [readings](../readings/forget-unrequested-notes.md)) names forgetting or a phrase for it (`get rid`, `no longer`, `gone`), a bare negation or change word aside, unless `claim_corrected` reads `UNFORGOTTEN_CLAIM_NOTE` or `HANDED_CLAIM_NOTE` among that reply's notes, or a person's message that `asks_to_forget` reads ([readings](../readings/forget-open-from-earlier-turns.md)); that call is refused by name as `FORGET_UNREQUESTED`, gets no `FORGET_NOT_KEPT_NOTE`, does not count in `TaintLedger.name_forget` and sets no `TaintLedger.forget_refused`, so the turn is recorded and the reply gets no note about deleting ([readings](../readings/forget-unrequested.md)). The only exit from a
dispatch without its outcome is the generator being closed mid-dispatch. The turn engine maps the pair
onto `ToolActivity` and `ToolOutcome`; a subagent puts steps on the spawning stream's `ProgressSink` and
drops outcomes (ADR-0029 decision 18). The yield vocabulary is in `loop_events.py`, one round's dispatches in `dispatch_round.py`. A round after one that streamed text is held by `OpeningHold` (`round_opening.py`) one opening sentence at a time, and each one is dropped when an earlier round of the loop streamed it word for word, or with only a closing `as you asked` or `as requested` added or left off or a contraction (`I've`, `I'm`, `it's`, `that's`) for its long form ([readings](../readings/reply-repeat-in-other-words.md#the-draws-2026-11-07)), and it holds a letter and opens with no markdown structure (a list number, a code fence, a heading, a table row, a list item or a quote is kept), since the cortex can open the round after a call with the sentences it wrote before the call. The round streams from its first sentence that is new, or from a sentence it already dropped once, so a sentence repeated after that one is kept and the repeat watch reads a round that loops; the next call message holds the text as shown, and a held sentence is still shown before an engine failure. No form of the call message stops the repeat, which the [readings](../readings/reply-repeat-across-a-tool-call.md#the-form-of-the-call-message-result-2026-10-31) measure.

The loop appends the tool-call and `Role.TOOL` result messages to `working` in place, and ends on a tool-free
step, a `None` dispatcher, or `MAX_TOOL_STEPS` (8) rounds that all dispatched calls, reported as
`observe_round_limit()` on `context.stops`. Five independent bounds apply (ADR-0009 decision 11, ADR-0048):
rounds cap how long it runs; `context.budget` caps what it may spend across them; `context.bounds` caps how
far any one completion decodes; the salience policy refuses a repeat; and `plan_round` caps how wide one round
may be. A call is charged only after `dispatcher.admits` passes, so a refused repeat costs nothing, and calls
past the allowance are still dispatched, so their `Role.TOOL` answers exist and their refusals are audited.

`plan_round(calls) -> RoundPlan` (`tool_round.py`, ADR-0009 decision 13) is the pure per-round cap:
a round over `MAX_CALLS_PER_ROUND` (16, half of `MAX_TOOL_DISPATCHES`) is cut to the cap plus one
overflow slot, refused as `ROUND_OVERSIZED` ahead of every other bound, and the rest are dropped. The inference adapter stops reading once a call past those starts, so a call past it reaches neither `plan_round` nor `TaintLedger.name_forget`.
The module also owns `call_message` and `result_message`, the two messages a round appends; each result is cut to its share of the loop's
`ResultRoom` (`tool_cut.py`, decision 20) of `ToolLoopContext.room_chars` characters, `RESULT_ROOM_CHARS` for the cortex and the deep phase and `subagent_room_chars` of one server slot for a subagent, unless it is a refusal or failure the brain wrote.

The loop draws the untrusted boundary (ADR-0013): each call is dispatched with the turn's taint state and the
tool's `confirm_required` flag, each result is observed by `context.taint`, and an `UNTRUSTED` result is fenced
by `wrap_untrusted` before it re-enters `working`. A call matching no advertised spec contributes no source.

## Registry combinators

Each is a `ToolRegistry` wrapping others, so the root builds a tool set the core knows nothing of.

- `CompositeToolRegistry(builtins, remote=None)` merges built-in tools (each a `BuiltinTool`, a
  `.spec` plus an async `invoke`) with an optional MCP registry: built-ins are advertised first and
  win on name, and duplicates raise `ValueError` at construction.
- `AggregateToolRegistry(registries)` unions registries in order, first of a duplicate name wins,
  and routes an invoke by a live `describe_tools` walk, so a dropped tool fails closed; a listing
  failure propagates as `ToolError`, and a tool a skipped server last listed fails as `SERVER_DOWN_MSG`.
- `SkipUnavailableToolRegistry(inner, *, name, report)` marks one registry optional: a listing
  failure becomes an empty advertisement, a `report(name, error)` call and `note_skipped(name)`;
  `held(tool)` reads the last good listing, and a call raising `ToolServerDownError` fails as
  `CUT_OFF_MSG`. The loop lists through `list_tools(lister, progress)` (`tool_skips.py`), which
  sends one `forgoing` status, `skipped_detail(names)`, naming the servers left out.
- `FilteredToolRegistry(inner, *, allow)` restricts the advertisement to an allowlist, refusing any
  other name as `ToolNotFoundError`. It only restricts and never grants.
- `ConfirmRequiredToolRegistry(inner, *, names)` advertises the named tools as `confirm_required=True`
  (`CORTEX_TOOLS_GATED`), so the brain decides which remote tool needs confirmation rather than
  trusting sidecar metadata. `ConfirmFreeToolRegistry(inner)` is the reverse, dropping every `confirm_required`
  spec and refusing such a name; it wraps the subagent tool set so a subagent is never handed one.
- `OwnTextToolRegistry(inner, *, own)` (`own_text.py`, ADR-0013 decision 10) re-marks a result
  `TRUSTED` exactly when its whole `content` equals the text a declared `OwnText(tool, render)`
  builds from the call's own arguments and the result has no image. It is the only place a remote
  result is trusted, and the root declares the email sidecar's four own answers through it.
- `LastLinesToolRegistry(inner, *, tools)` (`tool_tail.py`, ADR-0009 decision 5) asks a named tool for one more
  `tail` line than the call did and drops the empty line a final newline gives.
- `BoundedToolRegistry(inner, *, server, clock, timeout_s, list_timeout_s, retry_after_s)`
  (`tool_deadline.py`) cancels a call after `timeout_s` and a listing after `list_timeout_s` (never
  above `timeout_s`) with `asyncio.timeout`, raising `ToolError` naming `server`; a `TimeoutError`
  from beneath propagates untouched. After an overrun every verb fails at once, unsent, until
  `retry_after_s` has passed on `clock`; a clock set back ends the wait. `DEFAULT_TOOL_CALL_TIMEOUT_S = 60.0`
  is some four hundred times the slowest healthy call measured here. The built-ins are not wrapped.
- `SightedToolRegistry(inner, probe)` both hides and refuses `capture_screen` while a `VisionProbe`
  answers no (ADR-0029 decision 13). `VisionProbe` (`sighted.py`) reports whether the model serving
  this tier right now can read a picture; it never raises, returns `False` when it cannot tell, and
  caches nothing, a `/props` call costing about 1.5 ms. Fake: `ScriptedVisionProbe`.

## Built-in tools

All are cortex-only, so delegation is one level deep and a subagent can neither schedule nor escalate.
Each is a `BuiltinTool` in the `CompositeToolRegistry`; `forget_untrusted_memories` and `forget_memories` are in [brain-core-memory.md](brain-core-memory.md).

- `SpawnSubagentsTool(runner, store, clock, *, task_id_factory=<uuid4>)` is `spawn_subagents`
  (ADR-0010, ADR-0018, ADR-0072). `build_spawn_spec` (`spawn_spec.py`) builds its spec from the
  runner: an item is a bare string or `{instruction, model?, context?, role?}`, at most
  `MAX_SPAWN_BATCH` (8) per call; the `model` enum lists every roster entry unless the runner is
  tools-enabled or has one entry, and the `role` enum lists every role the runner holds. `invoke`
  checks the batch size first, persists one `SubagentTask` per item with the stamp's taint, its
  three work ids and the role's name, runs the batch together, and returns one `ToolResult` with a
  `[subagent N] …` block each, `UNTRUSTED` when any result is tainted. A progress sink on the stamp
  gets one `StatusUpdate(state="delegating", …)` and is passed on.
- `GetVolumeTool(body)` and `SetVolumeTool(body)` (`volume.py`, ADR-0023) read and set the host's
  system volume over a `BodyGateway`. Neither needs confirmation and every result is `TRUSTED`; bad
  arguments and a `BodyGatewayError` become an `is_error` result, worded by `body_failure_message`.
- `CaptureScreenTool(body, *, max_edge=0, max_bytes=0)` (`screen_tool.py`, ADR-0029) takes one
  required `target` argument, a string enum derived from `CaptureTarget`. A missing target is
  refused rather than defaulted and an unrecognized one is refused exactly, which with
  `RepeatSalience` fixes the ceiling at two captures per target and four per loop. Success is
  `UNTRUSTED` and includes the picture, its text being a brain-written description of sizes and a
  time that names no window title and no coordinates; every failure is `TRUSTED` with no image.
- `EscalateToBrainTool()` (`escalate.py`, ADR-0030 decision 1) is `escalate_to_brain`. It reads the
  turn's `EscalationSlot` off the dispatch stamp, checks the model-written `brief` (non-empty, at
  most `MAX_BRIEF_CHARS` of 4000, refused whole rather than truncated), writes `slot.brief`, and
  answers `ESCALATION_QUEUED_MSG`; the swap happens at the loop boundary. Its spec sets
  `confirm_required=True`, which buys the confirmation card on an untainted turn, under its own
  `ESCALATE_CONFIRM_REASON` text, and the dispatcher's refusal on a tainted one.
- `ScheduleTaskTool`, `ListScheduledTool`, `CancelScheduledTool`, `SnoozeScheduledTool` and
  `EditScheduledTool` (`schedule_tools.py` and `schedule_verbs.py`, with argument parsing in
  `schedule_args.py`, `schedule_verb_args.py` and `schedule_day_args.py`) are the five schedule
  verbs (ADR-0025). `schedule_task` takes `{kind: reminder|task, text, at | in_seconds,
  every_seconds? (at least 60, or 0 for a one-shot), model? (task only)}`, or `at_time` (`HH:MM`,
  which always repeats, so its spec sends a one-time time to `at`) with at most one of `on_days`,
  `on_month_days` or `on_dates` plus an optional `in_zone` and `starting` (an ISO date: the first fire is the rule's first match on or after it, and a day before today is refused). The listing states the current time
  and its spec names none, and each listed due time names its day. It refuses an `at` over 60 s past, a `task`
  on a `live_taint` turn (`TAINTED_TASK_MSG`), and any item past the `max_active` cap. A request
  matching an active item in kind, text, due time, recurrence and model (never a tainted item for a
  clean turn) adds nothing and returns `already scheduled` with its id, on a full schedule too.
  Creation, cancel and snooze results are `TRUSTED` and never echo stored text; the listing echoes
  text and so is `TRUSTED` only when every item listed is clean. A cancel is confirmed on a card
  showing the item's listing line without its day, flattened, at most `CARD_CHARS`. `edit_scheduled`
  takes the same `starting` with `at_time`, fills a missing `at_time` (and `in_zone`) from the item's own rule when the call gives a day selector alone, adds the editing turn's taint and refuses a task edit on a `live_taint` turn; its `at` alone (`schedule_edit_at.py`) moves a one-time item to an ISO-8601 date-time read as `schedule_task` reads its `at` (`parse_at`), through the store's `snooze`, so the item stays one time, read in `in_zone` when it names no offset (an offset beside `in_zone` is corrected), and is corrected beside `at_time`, `every_seconds`, `starting` or a day selector, or on an item that repeats; an `at_time` on a one-time item is refused with a result naming `at` and `repeat` unless the call sets `repeat` to true (`once_kept`); none of them raises.

## Schedules

The value types and the recurrence arithmetic are in `schedule.py`, the pure transitions both
stores apply in `schedule_transitions.py`, and the wall-clock rules in `schedule_calendar.py` and
`schedule_selectors.py`. A `SubagentScheduler` admits resources; a `ScheduleTicker` fires these.

- `ScheduleKind` is `REMINDER` or `TASK`: firing delivers text to the user, or runs an autonomous
  subagent. `ScheduleStatus` is `PENDING`, `FIRING` or `DONE`; cancel deletes the record, and
  `DONE` persists only while a fired one-shot reminder awaits delivery.
- `ScheduledItem(id, kind, text, session_id, due_at, created_at, every=None, rule=None, anchor=None,
  model="", tainted=False, status, deliverable_since=None, deliverable_due_at=None,
  deliverable_started_at=None, last_outcome=None)` is one schedule; `deliverable_due_at` is when the
  held fire was due and `deliverable_started_at` when its task run began. At most one of `every` and
  `rule` is set, checked in `__post_init__`, and `anchor` is the interval grid's origin, set only by
  a snooze so a recurring series keeps its cadence. `ScheduleClaim(item, token)` is one claim with the fencing token under which alone `finish` and `release` apply; `FireOutcome(fired_at, next_due, deliverable, outcome, tainted, started_at)` is one fire.
- `next_due(due_at, every, now)` is the pure interval recurrence: the first occurrence
  `due_at + k * every` strictly after `now`, so occurrences missed while the brain was down
  collapse into the single fire that just happened. `CalendarRule(hour, minute, on=DAILY,
  zone=None)` is the wall-clock form and `next_calendar_due(rule, after, zone)` its arithmetic,
  resolved through `DisplayZone.resolve` so a spring-forward gap fires just past the gap and a
  fall-back repeat fires once. The ticker calls `next_occurrence(item, now, zone)`.
- `DaySelector = Weekdays | MonthDays | YearDays` (ADR-0065 decision 3) is which dates a wall time
  falls on, a closed union so a rule has exactly one selector: `date.weekday()` numbers, calendar
  days `1..MAX_MONTH_DAY`, or ordered `MonthDay(month, day)` pairs bounded by that month's
  leap-year length. A date its period lacks moves to the nearest earlier one in it, so `{31}` is
  the last day of every month. No selector is ever empty, which bounds the occurrence search.
- `DisplayZone(name, tz)` (`schedule_time.py`, ADR-0065 decision 1) is what every model-facing
  schedule time renders through: `render(moment)` is the one canonical string, `resolve(naive)`
  reads an offset-less time as the zone's wall time with `fold=0`, and `resolve_after(naive, now)`,
  used for `at`, takes the later reading of a repeated hour whose earlier one is past. Stored times
  stay UTC instants and `UTC_DISPLAY` is the default. `ZoneResolver` turns an IANA key into a `DisplayZone`
  or `None`, `UTC_ONLY_RESOLVER` is the core default, the `zoneinfo`-backed one is injected at the
  root, and `ZoneContext(default, resolver)` bundles the two.
- `apply_snooze(item, until)` and `apply_edit(item, edit)` (`schedule_transitions.py`) are the two
  pure transitions both stores share. `apply_snooze` moves `due_at`, returns the item to `PENDING`,
  clears deliverability, and sets `anchor` to the pre-snooze `due_at` on a recurring item's first
  snooze. `apply_edit` clears `rule` whenever it sets `every` and leaves `due_at` alone; setting a
  rule is its one timing-moving branch, passed as a `RuleChange(rule, due_at)`. `acks_fire(item,
  fired_at)`, `fire_stamp(moment)` and `stamp_instant(stamp)` name one fire, `fire_stamp` being
  whole unix milliseconds and `stamp_instant` its inverse.
- `ScheduleStore` is the durable port with a fenced claim-then-finish protocol (ADR-0025): `add`,
  `get`, `list_active`, `cancel` (deletes outright, so it sticks through an in-flight fire),
  `claim_due(now, *, lease, limit)` (due `PENDING` plus lease-expired `FIRING`, oldest first, a
  fresh token per claim, undecodable records quarantined), `finish(claim, outcome)` and
  `release(claim)` (only under the claim's token; a stale claimant gets `False`), `deliverable`,
  `ack(item_id, *, fired_at)` (clears the slot only while it holds the fire `fired_at` names),
  `snooze`, `edit` and `detach_session(session_id)` (clears a deleted chat's id). A schedule
  outlives every swap and restart. Fake: `InMemoryScheduleStore`, adapter: `cortex_session`.

**Invariants.**

- Every dispatched call is audited, refusals and cancels included; no audit record has a live handle.
- A tool result marked `UNTRUSTED` is fenced before the model sees it and taints the turn.
- One turn's dispatch allowance is shared with every subagent it spawns and is never refilled.
