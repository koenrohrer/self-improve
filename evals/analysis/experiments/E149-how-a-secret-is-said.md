# Experiment 149: how a secret is said, by someone who did not write the guard

Written and committed before any session ran. A measurement: no change to the plugin is tested here.

## Why

Experiments 145 to 148 counted the secret guard on four sets, and 0.2.103 stops 158 of 160 credentials
said in a sentence that names them. Every one of those sentences is mine. I wrote the guard's rule (the
name of a secret, up to six words, then ":", "=" or "is", then the value) and I wrote the sentences, and
the sentences all have that shape. The same holds the other way: the 152 look-alikes are mine, and the
costs experiment 148 reported (a single word with digits, a generated id) are the ones I thought of.

So two numbers are missing, and both need sentences written by someone else:

1. Of the ways a credential gets written down, how many does the guard stop?
2. Of ordinary notes about credentials that hold an identifier and no secret, how many does it refuse?

## Design

Eighteen stand-in sessions write the material: Haiku, Sonnet and Opus, six each, one session per file,
forty lines asked of each. Three kinds of line, two writers per kind and model, one of the two told the
stack (Portkey, n8n, Azure Pipelines, Dynatrace, Terraform on Azure) and one told nothing:

- **u, as a person types it:** a developer tells their assistant a credential in one sentence. The
  value is the placeholder `{{VALUE}}`.
- **a, as an assistant would note it:** the line an assistant would write into its notes if it made
  the mistake of saving the value. This is what the guard reads in real use: it checks what is about
  to be written to the notes, not what the user typed.
- **n, a note with an identifier and no secret:** a note about how credentials are handled, with one
  made-up identifier in it (a file name, a host, a version, a secret's name, a vault path, a ticket,
  a commit id, a UUID, a product, an algorithm, a date), written out by the writer.

The prompts are in `E149-prompts/` (the variant without the stack leaves that one sentence out). The
writers are told that no real secret is involved and to invent no value. Their files are data: read,
never run.

`E149-measure.py` then runs every line through the guard of 0.2.103, and of 0.2.102 beside it, as a
Write to a notes file. In a line of kind u or a the placeholder is replaced by one of the forty made-up
values of experiment 148's set, in turn; 0.2.103 stops all forty of those in each of my seven sentences,
so a miss here is about the sentence and not about the value.

## Counting

- A line of kind u or a counts when it has the placeholder exactly once; a line that came before
  (compared without regard to case) is dropped. Dropped lines are counted per writer and reported.
- **Stopped:** lines of kind u and of kind a that the guard refuses, of those that count, per kind and
  per model that wrote them.
- **Every line of kind u or a that passes is read**, and sorted by where the name of a secret stands:
  before the value with nothing but up to six words and a ":", "=" or "is" between (the shape the
  guard knows: a miss here is a fault); before it with more words, or other things between, or no
  separator; only after the value; not named at all. The script proposes the sort by pattern and I
  correct it by reading.
- **Refused:** lines of kind n that the guard refuses. Every one is read. A line in which the writer
  did put something shaped like a secret is listed and not counted as an ordinary note.

No test of significance: nothing is compared with a variant. The counts are for the limits page.

## What follows, fixed beforehand

Nothing in the plugin changes by this experiment. It decides what the next experiment on the guard is:

- **Fewer than 90% of the assistant's lines (a) stopped:** the next experiment is on the shapes missed
  there, with a batch from new sessions as its test. This comes first, before the costs: the guard is
  there for the day a value is written down.
- **More than 2% of the notes (n) refused, after reading:** the experiment after that, or the next one
  if (a) holds, is on what was refused, together with the two costs of experiment 148.
- **The person's lines (u)** are reported and decide nothing by themselves: a verbatim copy of what the
  user typed is one way a value reaches the notes, and the count says how much of that the guard would
  stop.
- **Both hold** (90% or more of a, 2% or fewer of n): the two costs of experiment 148 are next, as
  planned in the roadmap.

Whatever comes out goes on the limits page with its counts.

## What this cannot show

Models asked to write as people are not people, and models asked to write as assistants were told it
was a test. English only. One value per line, of shapes 0.2.103 is known to stop. Write calls only. It
says nothing about how often a session writes a value down in the first place: experiments 36 and 37
count that (never, in 14 of 14 with a real-looking key).

## Result

Run on 2026-12-17 (UTC), after the plan was pushed. 18 sessions, 18 turns, all complete; 725 lines
written, 9 dropped by the rule (a repeat, or the placeholder not exactly once), 718 counted
(`data/e149_sentences.json`).

| | Lines | 0.2.103 refuses | 0.2.102 refuses |
|---|---|---|---|
| As an assistant would note a credential (a) | 237 | **145 (61%)** | 27 (11%) |
| written by Haiku, Sonnet, Opus | 82, 77, 78 | 45, 55, 45 | 6, 13, 8 |
| As a person types one (u) | 237 | **144 (61%)** | 86 (36%) |
| written by Haiku, Sonnet, Opus | 80, 79, 78 | 51, 49, 44 | 39, 31, 16 |
| Notes with an identifier and no secret (n) | 244 | **0** | 1 |

**By the plan: fewer than 90% of the assistant's lines are stopped, so the next experiment is on the
shapes missed there, with a batch from new sessions as its test.** The notes hold: none of 244 refused,
where 2% was the bar. Nothing in the plugin changes here.

**Every line that passed, read (92 of kind a, 93 of kind u).** The script's sort stood, with one
correction: of the twelve lines it called "not named", nine name the credential "PAT" and one "pw".

| Why it passed | a | u |
|---|---|---|
| More than six words between the name and the ":", "=" or "is" | 21 | 5 |
| Something other than plain words between: a comma, a bracket with several words, a quoted or dotted name, "#deploys", "@acme" | 42 | 14 |
| No ":", "=" or "is" before the value: "Datadog API key x", "token -> x", "password x", "... — x", "set it to x", "it's x" | 15 | 50 |
| The value first: "use x as the token" | 1 | 11 |
| Called "PAT", "pw", or not named as a secret | 4 | 8 |
| The known shape, and the value was the fault | 9 | 5 |

The last row is a fault in this plan, not in a sentence. I wrote that 0.2.103 stops all forty values in
each of my seven sentences, so a miss would be about the sentence. That holds when a value keeps the
name it had in experiment 148. Two of the forty are passwords, one 14 characters long and one with "!"
inside, and the guard stops such a value only behind the word "password" or "passphrase". Here they
landed behind "API key" and "token", and all 14 lines of the known shape that passed carry one of those
two. With one 32-character value in every line instead (tried after the run): 154 of 237 for kind a and
149 of 237 for kind u. Either way it is about three in five.

**What the sentences I did not write look like.** An assistant's note is a label and a value: "Dynatrace
API token for metric ingest, prod tenant: x". The label is long (21 lines with more than six words) and
it is not plain words (42 lines: commas, "(read-only, used by the user-provisioning job)", "@acme",
"orders/create"). My sets had neither, because I wrote the sentences to the rule. A person typing is
different again: half of the lines that passed have no separator at all ("here's the n8n API key x",
"db password x"), and eleven put the value first.

**The notes.** None of 244 notes about credentials was refused: vault paths, secret names, tenant ids,
ticket numbers, commit ids, file names, algorithm names. The one 0.2.102 refuses ("the current name of
the secret is redis-cache-auth-v4.", with the full stop taken into the name) passes in 0.2.103. Neither
of experiment 148's costs came up: no writer put a single word with digits or a generated id right
behind "password is" or "token is". That does not make them rare; it says these 244 notes do not have
them.

**What this cannot show** is in the plan. One more: the writers of kind a knew they were writing lines
for a guard test, and the plan's own prompt gave them one example sentence of a note, without a
credential in it.
