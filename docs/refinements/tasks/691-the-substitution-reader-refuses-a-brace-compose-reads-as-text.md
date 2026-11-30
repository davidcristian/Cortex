# The substitution reader refuses a brace compose reads as text

**Status:** open, waiting for its trigger
**Trigger:** a commit under `docker/` replaces a literal JSON value in a compose file with a
variable substitution, which is the change that would next want the JSON as that substitution's
default. Checkable with `git log -p -- 'docker/*.yml'`, reading for a removed line whose value opens
with `{` and an added one using a variable in its place; today the JSON values are the subagent
roster's endpoint list in `docker/docker-compose.subagents-roster.yml` and the two
`enable_thinking` template arguments, all literal
**Area:** repo-checks
**Origin:** [ADR-0063](../../adr/ADR-0063-compose-checks.md)
**Verified:** 2026-11-30

`scripts/composedefaults.py` raises `SubstitutionReadError` on any substitution whose body contains
a `{`, and a bare `{` in an argument now gets its own message: `${A:-{x}} carries a brace in its
argument, which this reader was not taught`. Compose reads the form. Measured with
`docker compose config` on v2.39.1, `${A:-{x}}tail` gives `{x}tail` with nothing set and `outertail`
with `A=outer`, so the substitution ends at the `}` balancing its opening and its default is `{x}`;
`${A:-{x}`, which no brace balances, gives `{x`, ending at the first `}`. Before the message was
added the reader called the bare brace a nested substitution, so the refusal was never a decision
about this form: it fell out of the nesting check.

Unlike a nested default, a brace-bearing default is one value, so `defaultcheck.py` could compare it
as text the way it compares a path. The case that would want that is a JSON value made
operator-settable with the JSON kept as its default.

**The fix.** In `_braced`, when the body contains a `{` but the balanced extent (`_spend_extent`)
contains no `${`, read the substitution to that extent and take the argument as the text between the
operator and the balancing `}`, falling back to the first `}` as compose does. A `${` inside stays
the nested refusal owned by
[R-502](502-the-substitution-reader-refuses-a-nesting-compose-expands.md). Widen the measurement
first to a JSON object nested two deep, `${A:-{"k": {"j": 1}}}`, and to a replacement operator, and
confirm `bindcheck.py`, whose own pattern reduces a bind source, is unaffected.

## History

- 2026-09-19: opened by the change that made the reader quote a brace-bearing substitution whole,
  recorded in [ADR-0063](../../adr/ADR-0063-compose-checks.md) decision 9; the measurement is in
  [compose interpolation](../../readings/compose-interpolation.md).
- 2026-10-02: checked again and the trigger has not fired. None of the four commits that changed a
  compose file since 2026-09-19 replaced a value with a substitution, and the JSON values are still
  the three literals the trigger names: the roster's endpoint list in
  `docker/docker-compose.subagents-roster.yml` and the two `'{"enable_thinking": false}'` arguments.
  `_braced` still raises on any body containing a `{`, `_brace_fault` still names a bare brace apart
  from a nesting, and the fix above still fits the code.
- 2026-10-17: checked again and not fired. No compose change since 2026-10-07 replaces a JSON
  literal with a substitution.
- 2026-11-07: checked again and not fired. No compose change since 2026-10-17 replaces a JSON
  literal with a substitution: the three since add variables and send a sidecar's stdout to
  `/dev/null`.
- 2026-11-27: checked again and not fired: no compose change since 2026-11-07 removes a line whose
  value opens with `{`, and the roster's endpoint list and the two `enable_thinking` arguments are
  still literal.
- 2026-11-30: checked again and not fired: the compose changes since 2026-11-27 add the
  `CORTEX_REPLY_RESEND_TRACE` pass-through, reword two memory comments and set the default of
  `CORTEX_REASONING_BUDGET` from `-1` to `512`, and none removes a value that opens with `{`. The
  roster's endpoint list and the two `enable_thinking` arguments are still literal.
