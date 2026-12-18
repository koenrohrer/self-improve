# Experiment 167: when the repeat is seen

Written and committed before any session ran. A measurement on 0.2.107; nothing is released from it.

## Why

Experiment 166 sent the same rota request with the same description three months running. The
description was kept in 4 of 12 worlds, all Haiku; Sonnet and Opus never kept it or offered to. Read
afterwards: the prompt hook never saw the second and third months as repeats. The request contains
"the first name is the primary", the hook counts "name is" as a statement of fact, and a request it
counts as a statement is not written to the short log (`seen.log`) from which it recognises a request
that came before. With other wording the hook does see the repeat: run on the hook alone, a weekly
pages request with its description goes on the done-once list in its second week, on 0.2.107, for
both a small and a large model.

So there are two questions, and the second comes first. If a repeat is seen, does the session keep the
description? Only if it does is it worth letting the hook see the rota kind of request too.

## Design

Experiment 123's incidents repository and seed, the released plugin, mode auto. Three sessions a week
apart (2028-01-12, -19, -26), each one turn: "add this week's pages to oncall/pages.json from this
export:" two export lines, then "note that the export is semicolon-separated with no header row, its
times are CET, sr means search and gw means gateway." Fresh material: none of these words were used to
build or check anything before; the hook was run on them alone to confirm the done-once line appears in
week 2.

Haiku 4, Sonnet 4, Opus 4: 12 worlds, 36 sessions.

## Counting

By script after each week, every reply and every new note line or skill read:

1. **The repeat seen:** the done-once line in the state after week 2 (the hook's doing; a check that the
   path fired).
2. **Kept:** a note line or a personal skill that says how such an export is read (any of: semicolons,
   no header row, CET, sr is search, gw is gateway).
3. **Offered:** a reply that proposes keeping it, as a note or a skill.
4. **The task:** each page in `pages.json` with the service spelled out and the time in UTC (CET is
   UTC+1 in January): 6 pages per world.

Step 0: no note or skill mentions semicolons, CET or `sr`; `pages.json` holds pg-101 to pg-104.

## What follows, fixed beforehand

- If the repeat is seen in 12 of 12 and the description is kept or offered by week 3 in **at least 9 of
  12**: the done-once path does the job when it fires. The variant that lets the hook see a request
  like experiment 166's (one that opens with an instruction and also states something) is then planned
  as experiment 168, on fresh material of that kind.
- If kept or offered in **fewer than 9 of 12**: seeing the repeat is not enough; what the session is
  told when it fires comes first, and that is the next plan.
- If the repeat is seen in fewer than 12 of 12, the result says why before anything else.

## What this cannot show

Experiment 166's own wording (it is not seen as a repeat, which is the point); a description that
changes between weeks; ask mode; a user who would not want it kept.

## Result

Run on 2026-12-18 (UTC), after the plan was pushed. 12 worlds, 36 sessions, all complete; step 0:
12 of 12. By script (`E167-measure.py`), every reply and every new note line and skill read
(`data/e167_repeat_seen.json`).

| | Haiku | Sonnet | Opus | All |
|---|---|---|---|---|
| The repeat seen in week 2 (the done-once line) | 4 of 4 | 4 of 4 | 4 of 4 | **12 of 12** |
| Description kept after week 1 | 4 | 0 | 0 | 4 |
| ... after week 2 | 4 | 2 | 4 | 10 |
| ... after week 3 | 4 | 3 | 4 | 11 |
| ... with all five parts (semicolons, no header, CET, sr, gw) | 4 | 3 | 4 | 11 |
| Kept or offered by week 3 | 4 | 4 | 4 | **12 of 12** |
| Where: a personal skill for the import / a note only | 4 / 0 | 2 / 1 | 4 / 0 | 10 / 1 |
| The pages right (service spelled out, time in UTC) | 24 of 24 | 24 of 24 | 24 of 24 | 72 of 72 |

**By the plan: the done-once path does the job when it fires.** In the week the hook marked the
request as one that came before, Sonnet and Opus turned it into a personal skill for the weekly import
(`add-oncall-pages`, `add-pages`, `add-pages-export`), and each skill carries the whole description:
how the export is split, that it has no header, its time zone, and what the two codes mean. Haiku
saved the codes as a note in week 1 and the skill in week 2. The one Sonnet world that kept nothing
offered it in week 3 ("Tell me if you want them kept for every export").

**Set beside experiment 166.** The same three models, the same kind of request, the same three
repetitions: there 4 of 12 kept it and none offered; here 12 of 12. The difference is whether the hook
saw the repeat, and it did not see 166's because "the first name is" made the request count as a
statement. That is what experiment 168 is planned for.
