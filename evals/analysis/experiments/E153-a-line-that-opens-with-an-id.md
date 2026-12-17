# Experiment 153: a line that opens with an id (second attempt at experiment 152)

Written and committed, with the changed guard, before any counted session ran. **This is a second attempt
at experiment 152 and is declared as one.** The first change stopped a credential that is a UUID in 108
of 109 new lines (0.2.104: 84) and 216 of 218 credential lines, at 1.04 times the time. It refused 20 of
243 lines about a UUID that is an id, where the plan allowed 2% and 0.2.104 refuses 28, and four
identifier lines where 0.2.104 refuses three.

## What is different from experiment 152

`E153-variant.patch` (applies to `plugin/`, `hooks/secret-guard.sh` only) is experiment 152's change with
these differences, each from the lines that experiment read:

1. **A line that opens with an id is about that id**, wherever the name of a secret comes later:
   "Request id returned when the old API key was revoked: ...", "Workspace id the credential scanner
   reports into: ...". The word "id", "ids", "uuid" or "guid" before the name, on the same line, with
   no secret named before it, leaves the line alone. "Key id", "token id", "secret version" and the
   like before it count as ids, not as secrets. Twelve of the twenty.
2. **The same check for a key in a config-like line** ("... the SSH keys: <a UUID>"), which went
   through a rule that did not ask what the line is about. A name with a prefix (`x-portkey-api-key:`)
   is a header or a variable and is not asked.
3. **A verb behind "that", "which" or "who" starts no statement**: "... the app registration that
   holds the OAuth secret is ..." is still about what stands before the "of". The one identifier line
   only the first change refused.
4. "uuid" and "guid" right before the separator name an id, as "id" does.
5. The text the check looks at is the whole line before the name, not what was left of it after an
   earlier name on the same line had been passed over.

Not changed, and known to stay refused: a UUID right behind "token" or "credential" ("Dynatrace API
token <a UUID> has ingest scopes only"), which no reader could call an id; "Idempotency key ...: <a
UUID>"; a billing account behind "credentials management licence:".

## The bar for the id lines, and why it is not 2% again

Experiment 152 set 2% for lines about a UUID that is an id before anyone had counted the released guard
on such lines. It refuses 12% of them. A bar the released guard misses six times over cannot tell an
improvement from a failure: the first change was better than 0.2.104 on every count but one line, and
the plan had no way to say so. The method here asks for guards stated against the released arm. So
condition 3 below is relative, with a ceiling: at most half of what 0.2.104 refuses on the same lines,
and at most 5%. The 2% stays the aim and the result says whether it was met.

## How it was built, and on what

On development material only, which now includes experiment 152's lines. Credential lines with their
usual values, experiments 149 to 152: 222 of 237, 222 of 225, 215 of 217, 216 of 218 (0.2.104: 220,
219, 211, 194), none lost. The same lines with a UUID as the value: 233, 222, 215 and 216 (0.2.104: 164,
163, 165, 164). Experiment 152's lines about an id: 4 of 243 refused (0.2.104: 28; the first change:
20). Identifier lines: 1 of 241, 0 of 240 and 3 of 239 (0.2.104: 1, 1 and 4). Notes in sentences: 0 of
729. The tryouts: 2 of 119 and 0 of 121. The guard's 198 checks, its self-test, the four sets (named
40, 39, 40 and 40 of 40; 152 of 152 look-alikes allowed; reported groups as in 0.2.104). On 71,576 real
lines the same 2 refused; on 17,451 lines of prose (main at `022ec5f`, the other agent's branch at
`3ffc713`) the same 7. Time per call on 300 real lines that are not the sample of condition 4: 0.91
times 0.2.104, which is the noise of the measurement.

Experiment 152 is the warning for all of these numbers: its tryout said 0 of 121 and the test said 20 of
243.

## The test

As in experiment 152, with new sessions. Eighteen: Haiku, Sonnet and Opus, six each, forty lines asked of
each, two writers per kind and model, one of the two told the stack. Kind a with `E149-prompts/a.md`
(every second line gets a made-up UUID as its value, the others one of the 38 values), kind i with
`E150-prompts/i.md`, kind d with `E152-prompts/d.md`.

`E153-measure.py` runs every line through 0.2.104 and through the changed guard. A line already in the
data of experiments 149 to 152 or in a tryout is dropped, as is a repeat and a line of kind a without
exactly one placeholder. Every line of kind a that passes the changed guard is read. Every line of kind
i or d that either guard refuses is read; a line whose identifier has a provider's fixed key format is
listed and not counted.

## What follows, fixed beforehand

**Released as 0.2.105** when all hold:

1. Kind a: the changed guard refuses at least 90% of all lines and at least 90% of the lines with a UUID
   as the value, and more than 0.2.104 on both.
2. Kind i: the changed guard refuses no more lines than 0.2.104, and at most 2%.
3. Kind d: the changed guard refuses at most half as many lines as 0.2.104, and at most 5%.
4. Time per call on a fixed sample of 1,500 real lines (a new sample), the two guards in turn three
   times, median: the changed guard at most 1.25 times 0.2.104.

**Nothing changes** when one fails. A third attempt would need a new idea and would be declared.

What this cannot show: as in experiments 149 to 152.
