# A reworded reply note keeps its earlier wording only by hand

**Status:** open, actionable
**Area:** repo-checks
**Origin:** [brain core tools](../../modules/brain-core-tools.md)
**Verified:** 2026-11-30

`model_text` (`reply_notes.py`) takes a note off the end of a stored reply when its text is in
`REPLY_NOTES` or in `EARLIER_WORDINGS` (`earlier_notes.py`). The second list holds the 43 wordings
that a published build appended before the current one, read from every committed version of the
brain's modules on 2026-11-30. Nothing fails when a note is reworded and its old wording is not
added. A reply stored with that wording then keeps the note in the text `forget_open` reads, and a
note that names forgetting there opens a forget, so the forget tool stays on the next request to
remember. `claim_corrected` reads only the current wording of the three claim notes, none of which
has an earlier one today.

## What to do

1. Add a scan that fails when a note wording of the published tree (`origin/master`) is in neither
   list. It reads that tree's note constants from the git blobs with `ast`, without importing it,
   and runs only where the published tree is in the clone.
2. When a claim note is reworded, make `claim_corrected` read its earlier wording as well.

## History

- 2026-11-30: filed when the earlier wordings were added to `EARLIER_WORDINGS`.
