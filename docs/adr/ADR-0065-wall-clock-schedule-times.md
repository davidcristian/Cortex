# ADR-0065: Wall-clock schedule times

**Status:** Accepted (2026-11-29)

## Context

[ADR-0025](ADR-0025-scheduling-reminders.md) stores a schedule's times as UTC instants and recurs an
item by a fixed `timedelta`. A user thinks in local wall time, so a reminder listed as `due
2026-07-22T18:00:00+00:00` reads wrong, and a fixed interval cannot follow the wall clock: a day is
23 or 25 hours long at a daylight-saving transition, so `every=1 day` fires an hour off twice a
year; a 30-day interval walks off the calendar every month; and a 365-day interval moves a day every
leap year and never corrects.

The core stays free of `zoneinfo`. Resolving an IANA key reads the system's tz database, which is an
impure step, so it belongs at the composition root and in adapters. A zone therefore reaches the
core as a value that already holds an abstract `tzinfo`.

## Decision

### 1. A display zone for every model-facing time

`CORTEX_SCHEDULE_TZ` (default `UTC`, the host's zone under the stack recipes of decision 5) is
validated through `zoneinfo` when `ScheduleConfig` is built, so a misspelt key such as
`Europe/Bucarest` fails the process at startup with the key named. The base
`docker-compose.yml` passes it to the brain. The root resolves it into `DisplayZone(name, tz)`
(`cortex_core/schedule_time.py`, default `UTC_DISPLAY`), which the rendering built-ins and the
ticker share.

- **`render` is the one rendering of a model-facing time**, and the tool descriptions name the zone
  (`schedule_task` reads a naive time in it, `list_scheduled` labels due times with it). A
  label left as `UTC` over local numbers would state a false fact.
- **A naive `at` means wall time in the display zone.** Once the model reads local times it writes
  them back, and a refusal costs a round trip it may not recover from. An `at` with an offset is
  honoured as written. An `at` more than 60 s past is refused all the same (ADR-0025 decision 3),
  since a stored past time fires at once; the refusal names the current date-time.
- **`fold=0` settles the two irregular wall times**: an hour repeated at a fall-back transition
  takes the earlier offset, and an hour skipped at a spring-forward transition is read with the
  pre-transition offset, which puts it just past the gap. One exception covers a one-time `at`:
  when the earlier reading of a repeated hour is already past, it takes the later one
  (`DisplayZone.resolve_after`). At 02:45 in the second pass, 02:55 means ten minutes ahead, and
  the earlier reading would be an hour past and fire at once
  ([readings](../readings/schedule-time-edges.md)).
- **`resolve` and `render` both normalize through UTC.** `datetime.astimezone` returns its input
  unchanged when the zone already matches, so a freshly resolved gap time rendered as a wall time
  that never occurs, while the same instant read back from the store rendered correctly. The
  creation confirmation and a later listing would have disagreed about one item.
- **Every cortex and deep request names today's date in the zone**, as a system message after the
  security preamble and before any recalled memories (`today_sentence`, `turn_context.py`), so a
  model without the schedule tool knows which day it is and which daylight-saving offset applies.
  It is the weekday and date, not the time. The engine reuses its cached prompt only up to the
  first token that changed, and this message comes before the whole history: a time
  to the minute made the second turn of a twelve exchange session process 1,264 prompt tokens
  again where the date processed 25, while the date costs one such turn a day
  ([readings](../readings/today-in-the-request.md)). With no schedule store the message goes on
  with `REMINDERS_OFF_SENTENCE` (`schedule_off.py`), which says no tool can set a reminder: with
  the date alone a reminder turn more often ended at the round limit, the cortex repeating its one
  tool, and with this sentence none of 128 did, against 4 to 7 of 32 per draw with no date message
  ([readings](../readings/refused-repeat-rounds.md#the-reminders-off-sentence)).
- **No tool description names the time.** The tool declarations also come before the history on
  every tier, so a time to the second in `schedule_task`'s description made a second turn reuse 1
  cached token where the same turn without it reused 2,608 of the first turn's 2,613. The time
  reaches the model in results: a refused past `at` and the `list_scheduled` result name the
  current date-time, a confirmation names the due time and its day, and `in_seconds` needs no clock.
  Every reminder drawn kept its due time, 40 of 40 either way ([readings](../readings/today-in-the-request.md#the-schedule-tools-description)), and the
  refusal of a daily rule in decision 2 keeps a one-time time after midnight from repeating.
- Stored times, the guarded state transitions and the interval arithmetic stay in UTC instants.

### 2. Calendar rules recur on the wall clock

`CalendarRule(hour, minute, on, zone)` (`cortex_core/schedule_calendar.py`) is a named wall time, a
day selector (decision 3) and an optional zone (decision 4). `next_calendar_due(rule, after, zone)`
returns the first occurrence strictly after `after`, and `next_occurrence` in `schedule.py`
dispatches between an interval and a rule. An item has one or the other, never both (ADR-0025
decision 2).

- **The first fire is derived from the rule.** `at_time` excludes `at` and `in_seconds`, a day
  selector without `at_time` is refused, and `every_seconds` with `at_time` is refused with the
  alternative named, so the model never has to keep a due time and a recurrence consistent by hand.
  An edit that sets a rule derives its next occurrence the same way (ADR-0025 decision 9). An edit
  that gives a day selector and no `at_time` keeps the item's own wall-clock time and zone when the
  item has a rule, so moving a repeat's day takes one call; an item on a fixed interval has no wall
  clock to keep and is corrected.
  An optional `starting` date moves the first fire to the rule's first match on or after that
  day in the rule's zone; a day before today is refused with today's date, and `starting`
  without `at_time` is refused, since `at` already names a first fire. An edit that sets a rule
  takes the same `starting` through the same `repeat_after`. The record holds no separate start:
  `due_at` is the first fire and each later one is computed after a fire, so an edit that sets a
  rule without `starting` computes from now, and its result names the new first fire so the reply
  can say it moved. Storing the start would change the stored form for a move the result reports.
- **Daylight saving is decided once**, by decision 1's `resolve`: an occurrence inside a gap fires
  just past it, late but never skipped, and one inside a repeated hour fires once. A reminder that
  silently does not happen is worse than one an hour late.
- **A rule is its own grid**, so a snoozed calendar item takes no `anchor` and returns to its
  cadence after the snoozed fire.
- **The ticker reads the deployment zone from `TickerSettings`**, the value the built-ins get,
  because setting the next occurrence is wall-clock arithmetic and must use the same zone that
  creation used.
- The creation confirmation and the listing share one recurrence phrase (`recurrence_phrase` in
  `schedule_render.py`), so they cannot describe one item differently. Both also name the due
  time's day counted from today in the zone it renders in (`relative_day`), such as `(tomorrow)`:
  without it, a reply near midnight repeated the person's "today" over an item due tomorrow
  ([readings](../readings/schedule-time-edges.md#t6-results)).
- **A daily rule the message does not state is refused once.** A `schedule_task` call with
  `at_time` and no day selector is refused once per time of day in a turn when `names_repeat` reads
  no repeat in the person's message (`schedule_daily_unasked.py`); the result names `at` and the next date-time
  of that time, and a call at that time in a later round runs, while every such call in the refused one's round is refused too ([readings](../readings/schedule-daily-refusal.md#two-calls-in-one-round)).
- **A daily rule's confirmation says it repeats.** `at_time` with no day selector is the form a
  one-time request ("at 9") is mistaken for, so its confirmation adds that the item repeats every
  day and that `edit_scheduled` with `every_seconds` 0 makes it one time. The model reads that in
  the same turn and either corrects the item or tells the user it repeats. A rule on chosen days
  has no such note ([readings](../readings/schedule-time-edges.md)). A model can also store the
  daily item and say nothing about the repeat, so the brain records the ids of the daily items a
  turn left (`TaintLedger.daily_stored`, `schedule_daily.py`), counting an item `edit_scheduled`
  gave `at_time` with no day selector, even a one-time one, and appends `DAILY_STORED_NOTE`
  when no sentence of the reply states a repeat in English, German, French, Spanish or Romanian.
  A question, a condition, an offer or a negation states none, so a doubtful reply gets the note
  ([readings](../readings/schedule-one-time-in-other-languages.md)). A purpose clause
  (`so you don't forget`, `pour que`, `damit`) and `like you asked` are read past, since they say
  why a repeat was set and do not make it a choice. An edit with `repeat` true, `at_time` and a
  day selector turns a one-time item into a rule on those days, so the brain records that item
  too when the edit's result says it was one time before the edit (`ToolResult.was_once`)
  (`TaintLedger.made_repeating`, `schedule_made_repeating.py`) and appends
  `MADE_REPEATING_NOTE` under the same reply check
  ([readings](../readings/schedule-edit-repeat.md)). A rule with no `starting` first fires today
  when its time has not passed, so when a repeat a `schedule_task` call stored, or an
  `edit_scheduled` call re-timed with `at_time` or a day selector, first fires on a
  day before the one the person's message names (tomorrow, the day after, or one weekday), the
  brain appends `FIRST_FIRE_NOTE` naming that first fire's day, date and time
  (`TaintLedger.early_first_fire`, `schedule_first_fire.py`). A `schedule_task` call storing
  `on_days` short of every day under a reply stating no weekly repeat in any of the five
  languages (an every-day phrase states none) gets `WEEKLY_STORED_NOTE` naming
  those weekdays, the new ones after a later edit of the turn moves it to other weekdays
  (`TaintLedger.weekly_stored`, `schedule_weekly_stored.py`). No call is refused or
  changed for either ([readings](../readings/schedule-daily-first-fire.md)).
- The record gains an added `rule` object, decoded with `.get` so an older record reads as having
  none; a rule that is present is decoded strictly, so a malformed one fails loudly rather than
  becoming a one-shot.

### 3. Day selectors: weekly, monthly and yearly

`on` is a closed union of three frozen values in `cortex_core/schedule_selectors.py`: `Weekdays`
(`date.weekday()` numbers; the default `DAILY` is all seven), `MonthDays` and `YearDays`, a set of
`MonthDay(month, day)` pairs, since annual dates such as 25 December and 1 January cluster across
months. `MonthDay` sorts chronologically within a year, which the search and the codec use.

- **A day the month lacks clamps to its last day; the month is never skipped.** `[31]` fires on 30
  April and on 28 or 29 February, and is how "the last day of the month" is said. 29 February fires
  on the 28th in a common year. A clamp that collides with another day fires once. Skipping would
  mean a reminder that silently does not arrive in some months, the worst outcome this feature has.
- **The search always terminates.** A selector is never empty, and each answers `walk(start)` with
  its window's dates from `start` onward plus one fallback in the next window, which is later by
  date and so later by instant in any zone. `next_calendar_due` has one body and no iteration cap. A
  rule walking past `date.max` ends the recurrence (`None`). The `>= start` filter inside `walk`
  saves resolutions; the strictness is enforced by `instant > after`.
- **The model writes three named fields**, mutually exclusive: `on_days` (weekday names),
  `on_month_days` (integers) and `on_dates` (`MM-DD`). A full ISO date is refused rather than
  truncated, since dropping the year would answer a different question. `on_dates` is not called
  `on_year_days` because a year day means the ordinal 1 to 366, and a model reading it that way
  writes `[359]` for Christmas.
- **One module owns the vocabulary.** `schedule_day_args.py` parses the day fields and holds their
  JSON-schema properties for both `schedule_task` and `edit_scheduled`, so the two verbs cannot
  describe it differently. `at_time` stays with each caller, whose meaning differs between them.
- **The codec tells variants apart by key**: `days`, `month_days` or `year_dates` (pairs as
  two-element arrays), and a record without either newer key reads as weekly.

The union is closed over the three cycles a wall-clock rule names. An nth-weekday rule ("the second
Tuesday") would be a different kind of selector.

### 4. A per-rule zone

A rule may have its own IANA zone, written as `in_zone` on `schedule_task` or `edit_scheduled` and
accepted only with `at_time`, since an interval has no wall clock to place. Without one the rule
follows `CORTEX_SCHEDULE_TZ`, so changing that setting moves those rules with the user, which is the
wanted meaning for an assistant that travels with one person.

- **In memory the rule holds a `DisplayZone`; the record stores only the name**, as an added `zone`
  key inside `rule`, written only when set.
- **Names are resolved through a `ZoneResolver` port** (`resolve(name) -> DisplayZone | None`). A
  per-rule zone comes from an open set, so it cannot be resolved once at startup; a name arrives
  only as model input or a stored record. The core's default is `UTC_ONLY_RESOLVER`; the root
  injects the `zoneinfo` resolver, passed with the default zone as one `ZoneContext`. An unknown key
  is a correction the model reads, not an enum on the tool description.
- **The codec resolves stored names itself** (`ZONEINFO_RESOLVER` in
  `cortex_session/zone_resolver.py`, the rule decoder's default argument), which keeps the resolver
  out of `RedisScheduleStore` and its call sites.
- **An unresolvable stored zone is a corrupt record** and fails loudly with the key and zone named.
  The boundary validates every name, so only a tz database change can produce one, and falling back
  to the deployment zone would fire the rule at a wall time nobody asked for.
- **A rule with a zone renders in that zone**: the confirmation, the listing and the edit result
  show `due_at` there, and `describe` appends the zone name, so the listing states which zone a bare
  wall time means.

### 5. The stack recipes pass the host's zone

`just up`, `just up-gpu` and `just up-modelhost-loopback` set `CORTEX_SCHEDULE_TZ` from the host
when it is unset, through `docker/host-zone.sh`: `timedatectl`, else `/etc/timezone`, else the
`zoneinfo/` path that `/etc/localtime` links to, which covers Linux and macOS. The brain container
runs in UTC and cannot read the host's zone, and the overlay shows no times, so a `UTC` default on
a host in another zone moves every bare time by the offset and nothing the person sees shows it
([readings](../readings/schedule-time-edges.md#t3-the-zone-chain-on-the-default-deployment)).

- **An explicit setting always wins**, and when no source names a zone the script prints nothing
  and the compose default `UTC` applies.
- On Windows the recipes run in the WSL distro, and WSL's init maps the Windows zone into the
  distro's `/etc/localtime` and `/etc/timezone`, so they read the Windows zone.
- A stack started with plain `docker compose` keeps `UTC` unless the variable is set, and the live
  test recipes keep it on purpose, so their results do not depend on the host.
- **The zone is read once, when the stack starts**, which keeps decision 2's single zone for the
  ticker and the built-ins. A machine that changes zone while the stack runs keeps the old one
  until the brain is recreated
  ([R-884](../refinements/tasks/884-follow-a-zone-change-without-restarting-the-stack.md)).
- The zone in use is read with `docker exec cortex-brain-1 printenv CORTEX_SCHEDULE_TZ`, and the
  `schedule_task` parameters state it, so the brain writes no startup line for it.

## Consequences

- One daylight-saving policy serves a naive `at`, every calendar occurrence and every clamp: an
  irregular date or hour moves an occurrence and never deletes one.
- The brain image must include a tz database; `ZoneInfo` on an image without one fails every key but
  `UTC`. The slim Debian runtime image does include one.
- Tests resolve the daylight-saving cases against real `ZoneInfo` zones on both sides of UTC. A rule
  read against the UTC date instead of the local date is visible only west of UTC, where the UTC
  date is already tomorrow, so that direction is asserted.
- No record version bump or migration: `anchor`, `rule`, the selector keys and `zone` are all
  additions, and a record that does not use a newer capability encodes as before.
- Two times of day on one rule, or a wall-clock window on a sub-daily interval, have no form today.
  Each would be an addition: a set of times on `CalendarRule`, or a fourth selector.

## Alternatives rejected

- **Cron expressions.** A parser is a dependency or about 150 lines of pure core serving one field,
  a small model writes `0 9 * * 1-5` subtly wrong in ways that validate, and POSIX cron cannot
  express an nth or last weekday either, so it would not cover the rule most likely to be missed.
- **A `month_days` field beside the weekday set.** A monthly rule would have a weekday field it
  ignores, and "one selector per rule" would become a cross-field check instead of a shape.
- **One polymorphic `on_days`** taking names or numbers: a small model mixes the vocabularies.
- **A single `month` with a day set for yearly rules**: it cannot say 25 December and 1 January.
- **Skipping a month that lacks the day**, for the reason in decision 3.
- **A zone required on every rule**: the common single-zone case would write a key for nothing, and
  rules that should follow the user would stay behind.
- **The body reports its zone over the gRPC interface**, used when `CORTEX_SCHEDULE_TZ` is unset.
  The zone would become per connection state that the store, the ticker (which runs with no body
  connected) and every built-in read on each use, and Windows needs a zone name lookup checked
  only on a real desktop. It stays the follow-up for a zone that changes while the stack runs.

## Related

- [ADR-0025](ADR-0025-scheduling-reminders.md) (the store, the verbs and the ticker these times
  feed), [brain-core](../modules/brain-core.md), [brain-session](../modules/brain-session.md),
  runbook [scheduling](../runbooks/scheduling.md).
