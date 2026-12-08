# A compile update revises the note in place

A compile update used to append a dated `## Update (date)` section, with its own `## Evidence` list, below the note as it stood. The draft wrote that section without being sure it had seen the note, so it was told to write only what was new. Over months a note became a stack of fragments: the original text at the top, then updates that repeated it in other words, then updates that contradicted it. The original text stayed first, so a reader, a search hit or an agent saw the oldest version before the correction. Reflection was meant to fold the stack back, but it kept the whole old page in a `## History (pre-reflection …)` block, it skipped decision notes, and it was limited to 3000 output tokens.

A full read of one vault on 2026-12-08 found that most notes with more than two updates restated the same facts several times, and that several said one thing at the top and the opposite in a later update. The cleanup rewrote 482 notes by hand-supervised agents. This ADR keeps them clean.

## Decision

1. When the draft updates a note whose full text it was shown (one of the batch's similar notes), its body is the note's complete revised text: every section, the new facts merged where they belong, outdated statements corrected, and a reversal stated in the text ("Until DATE: X. Now Y, because Z."). The compiler replaces the note's prose with it, keeps the title, merges the Evidence list and the Related links, and merges the claims ledger. Old `## Update` sections and a `## History (pre-reflection …)` block are dropped from the prose; their evidence lines are kept.
2. The compiler checks the revision before using it. A revision shorter than half of the old prose is treated as a fragment and appended as before. A note the draft was not shown is still appended as before, because a model cannot revise text it has not read.
3. Reflection writes no History block and removes an existing one. Git and the transaction's 2-day undo window keep the previous text. Reflection also revises decision notes, with the same rule for reversals, and has a larger output budget.
4. The capture classifier is shown what earlier checkpoints of the same session already wrote, so it does not capture the same facts again, and it receives the full classification rules, which the live capture path had not sent.

## Consequences

- Rule 12 of the operating contract changes: a decision note is revised in place like any other note, and its history is the reversal line in its text, Git, and the transaction log. Superseding by a new page with `status: superseded` stays the tool for a replaced topic, not for a corrected fact.
- A note's text is the current state of the knowledge, not a log of how it was learned. The evidence list keeps every source a revision drew on.
- A bad revision replaces good text. The half-length guard, the critique that sees the revision, the transaction's undo window and Git limit that risk; the previous text is not kept inside the note.
- The draft and critique programs change, so every cached plan is drafted again once.

## Considered Options

- Keep appending and rely on reflection: rejected. Reflection runs rarely, kept the old page inside the new one, and never touched decisions, which is where contradictions hurt most.
- A separate revise call per updated note after the critique: rejected for now. It costs one more model call per note and needs its own cache binding; showing the note to the draft that already holds the facts gets the same result in the same call.
- Revise notes the draft was not shown by fetching them first: deferred. It needs a second draft pass; the append fallback keeps those cases safe.
