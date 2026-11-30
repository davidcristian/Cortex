# A note stored in an earlier wording reaches the model as its own text

**Status:** open, actionable
**Area:** cross-cutting
**Origin:** [brain core turn](../../modules/brain-core-turn.md)
**Verified:** 2026-11-30

`model_text` (`reply_notes.py`) cuts the notes the brain appended from the end of each stored
reply before the history goes to the model (`tool_loop.py`). It finds a note only in the wording
`REPLY_NOTES` holds now. On 2026-11-30 the repeat note (`REPEATED_LINE_NOTE` and
`REPEATED_LINE_NOTES`, `repeat_watch.py`) changed from saying the answer started repeating the
same line to saying it started repeating itself. A reply a published tree stored with the earlier
wording keeps that note in every later request, as text the model wrote. Checked on 2026-11-30:
`model_text` returned a reply ending in each of the five earlier forms unchanged, and cut the
current form. Every note reworded since the store first held replies does the same.

## What to do

1. Keep the earlier wordings of each note in a list `model_text` reads beside `REPLY_NOTES`,
   collected from git history, and test that a reply ending in an earlier form is cut as one in
   the current form is.
2. Or decide that an earlier note in a stored reply costs nothing a draw can show, and close this
   as declined with that reason.

## History

- 2026-11-30: filed from the audit of the repeat watch that reads the items of one line
  ([ADR-0048](../../adr/ADR-0048-generation-bounds.md)).
