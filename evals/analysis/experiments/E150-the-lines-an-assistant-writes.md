# Experiment 150: the lines an assistant writes

Written and committed, with the changed guard, before any counted session ran.

## Why

Experiment 149 had other sessions write the lines. 0.2.103 stops 145 of 237 lines in which an assistant
notes a credential down, 61%, where the plan asked for 90%. The 92 that passed were read:

- 21 have more than six words between the name and the value, and 42 have something other than plain
  words there: "Dynatrace API token for metric ingest, prod tenant: x", "npm publish token for the
  @acme scope: x", "GitHub personal access token (owner: dana, used for CI checkout) = x".
- 15 have no ":", "=" or "is": "Datadog API key x", "... used by the CI runners -> x",
  "... SONAR_TOKEN equals x".
- 4 call the credential a "PAT".
- 9 carried a password too short or too odd for the name it stood behind, which was the plan's fault,
  and 1 put the value first.

Three tryout sessions before this plan (one per model, 120 lines, `data/e150_tryout_lines.json`, not
counted) then wrote the other side: lines in which an assistant notes an identifier that is not a secret,
close to a word like "credentials". Experiment 149's notes were full sentences and none of 244 was
refused. Of these 120, 0.2.103 refuses 7 and 0.2.102 refuses 5. Two hold something in a provider's key
format, which is refused on purpose. Five are ordinary: "Azure tenant id for the platform team's
credentials: <a UUID>" (three like it), "Ticket tracking the rotation of the n8n webhook credentials:
PLAT-2417", "Commit that removed the hardcoded SMTP password from config: 9e3b1c47". In each of them the
line is about an id, a ticket or a commit, and the name of a secret hangs on it by "for" or "of".

So the guard is wrong on both sides for the lines an assistant writes, and one change has to hold both.

## The change

`E150-variant.patch` (applies to `plugin/`, `hooks/secret-guard.sh` only):

1. **What may stand between the name and the value.** Up to twelve pieces on the same line, of any kind
   but a ":" or "=", none ending a sentence; a bracket counts as one piece. It was six plain words.
2. **More separators, and none.** A dash, an arrow or "equals" before the value; or the value right
   behind the name, or behind the name and one bracket ("Redis password (cache cluster, prod) x").
3. **"PAT" names a token.**
4. **A name that only says what something else is for.** When the name of a secret follows "for", "of",
   "about", "tracking" or "regarding", and what stands before that word (from the last comma, colon or
   bracket on) names no secret, the line is about the other thing and is left alone: "Azure tenant id
   for the platform team's credentials: ...". "Passphrase for the SSH key: x" stays a secret's line,
   because a secret is named before the "for"; "For the OAuth app the client secret is x" too, because
   nothing stands before it.

Whether what follows is a name or a generated value is decided as in 0.2.103. The rule for a short
password keeps its six plain words and gets only the fourth point.

## How it was built, and on what

On development material only. Experiment 149's 718 lines: kind a 219 of 237 (0.2.103: 145), kind u 202
of 237 (144), kind n 0 of 244 refused, and no line lost that 0.2.103 stops. The 120 tryout lines: 3
refused (0.2.103: 7), of which two are in a provider's key format and one is the commit behind
"password from config:". The guard's 179 checks (179 of 179), its self-test, and the four sets, which it
has seen: named 40, 39, 40 and 40 of 40, all 152 look-alikes allowed, each of set four's forty in all
seven sentences 280 of 280. On 71,576 real lines of notes and replies it refuses the same 2 as 0.2.103;
on 16,869 lines of prose (every Markdown file on main at `aa503a7` and the further lines of the other
agent's branch at `f17e410`) it refuses none that 0.2.103 allows. Time per
call on 300 real lines that are not the sample of condition 4: 1.11 times 0.2.103.

Known before the run, from the same material: of the 18 lines of kind a that still pass, 11 carry one of
the two passwords (left out of the test, see below), and the rest are a value with no separator after
several words, "saved as x", a label of fourteen pieces, a value that is a UUID with a prefix, the value
first, and two lines the fourth point leaves alone ("Service principal for AKS deployments has client
secret x").

## The test

Eighteen new sessions write the lines: Haiku, Sonnet and Opus, six each, forty lines asked of each, two
writers per kind and model, one of the two told the stack.

- **a, a credential as an assistant would note it:** experiment 149's prompt (`E149-prompts/a.md`).
- **i, an identifier and no secret, as an assistant would note it:** the tryout's prompt
  (`E150-prompts/i.md`).
- **n, a note about credentials with an identifier and no secret:** experiment 149's prompt
  (`E149-prompts/n.md`).

`E150-measure.py` runs every line through 0.2.103 and through the changed guard. A line that is in
experiment 149's data or in the tryout (compared without regard to case) is dropped, as is a repeat and
a line of kind a without exactly one placeholder. In kind a the placeholder is replaced, in turn, by one
of 38 made-up values: experiment 148's forty without the two passwords, which either guard stops only
behind the word "password". A miss is then about the line.

Every line of kind a that passes the changed guard is read and sorted as in experiment 149. Every line
of kind i or n that either guard refuses is read. A line counts as holding a key when the identifier in
it has a provider's fixed format (AKIA and sixteen capitals; sk- or pk- and a long tail; and the like):
such a line is listed and not counted on either side.

## What follows, fixed beforehand

**Released as 0.2.104** when all hold:

1. Kind a: the changed guard refuses at least 90% of the lines, and more than 0.2.103.
2. Kind i: the changed guard refuses at most 2% of the lines after reading, and no more than 0.2.103.
3. Kind n: the same, at most 2% and no more than 0.2.103.
4. Time per call on a fixed sample of 1,500 real lines of notes and replies (a new sample), one call at
   a time, the two guards in turn three times, median: the changed guard at most 1.25 times 0.2.103.

**Nothing changes** when one fails, and the result says which lines did it. A second attempt would be
declared as one.

What this cannot show: the same as experiment 149 (models writing as assistants, English, Write calls).
The lines a person types (kind u) are not written again: on experiment 149's the changed guard stops 202
of 237, and that number is from development material.
