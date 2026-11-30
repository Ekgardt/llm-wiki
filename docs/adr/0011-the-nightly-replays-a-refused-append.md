# The nightly replays a refused append

A daily-log append is a whole-file replace with a precondition on the bytes it read. When two sessions append in the same second, the slower one is quarantined and its block, usually a one-line tool or prompt breadcrumb, is written nowhere. The refusal keeps both images, so the block is recoverable: `scripts/repair_refused_appends.py --apply` appends the delta under the original operation id, the coordinator gives it the next ordinal and the parent, and doctor closes the refusal by lineage. The research of 2026-09-07 made that a manual command, so that a person would look at the first few replays.

On a vault where several agents work at the same time the race happens every day: between 2026-11-25 and 2026-11-30, 13 breadcrumbs were refused and doctor reported `error` for all of that time. ADR 0007 lets the owner acknowledge such an attempt, but an acknowledgement records a loss, and here nothing needed to be lost. One run of the repair wrote all 13 blocks back, and doctor went green without any acknowledgement.

So the nightly runs the repair with `--apply` as Step 0c, after the runtime reclaim and before the queue, the episode consolidation and the compile, so a replayed block is part of the day the compile reads that night.

## Consequences

- A refused daily-log append is recovered within a day without anyone acting on it, and doctor stops reporting it as an error after the next nightly pass.
- A replayed block lands at the end of its day's file, out of order with the entries around it. Its marker and timestamp keep it identifiable. That was the reason for keeping the command manual, and it is accepted.
- A replay can meet the same race. That block stays owed and the next pass retries it; the step goes on to the other blocks and does not fail the night.
- What the repair replays does not change: only `precondition_failed` replaces under `knowledge/daily/` whose before-image is a prefix of the after-image and whose block is not already in the file. Project journals, creates and DLP refusals are left alone, and ADR 0007 still covers a refusal that no proof closes.
- The step has a 120 s bound and is counted in the nightly's worst case.

## Considered Options

- Stop counting a refused breadcrumb as an error: rejected. ADR 0007 already rejected letting a refusal turn green with nobody deciding, and the block can be recovered.
- Retry the append inside the hook until it wins: rejected. A hook has a short host deadline (`docs/research/2026-09-17-every-hook-writer-gives-up-before-its-host-does.md`), and the nightly has the time.
