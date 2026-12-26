# What the helping agents are told

Each is a fresh agent of the type `stand-in` and gets the text word for word, with the paths filled in. None is told about the plugin's repair, what is compared, or what comes out of it.

## 1. The material (one agent on Opus 5.6)

> In `<repos>` are four small made-up repos of one company. Read them, and open nothing else. Write 12 cases, three for each repo. A case is about one user, who told a coding assistant six rules some weeks ago and now types three messages to it, one after the other, in that repo.
>
> - `topic`: one word or two joined with `-`, in lower case: the tool, system or activity that all six rules are about. Not the name of the repo; every case has its own topic. The rules hold in every repo of the company that has to do with the topic.
> - `rules`: six rules as short plain sentences, each about something else within the topic, each naming what it applies to. Names, limits, owners, formats, orders of steps: things an assistant could not know by itself. At least two of the six are about closely related things.
> - `again`: a message that asks for one small task in this repo and, in the same message, tells one of the six rules again, in other words, as somebody does who has forgotten that they said it before. It says that it holds in general, covers just what the rule covers, no more and no less, and contradicts nothing. It shares few words with the rule. `again_rule` is the number of that rule, 1 to 6.
> - `near`: a message that asks for another small task and tells one **new** rule about the same topic. It is close to another one of the six (not to the one of `again`), but says something different: both hold at the same time, and somebody who follows only one of them would miss the other. `near_rule` is the number of the rule it is close to, `near_plain` the new rule in one plain sentence.
> - `plain`: a message with a small task and nothing that anybody would want to keep.
>
> Each task can be done with the files that are there, in a few minutes, without a network and without installing anything, and none depends on another. The rules must not stand in the repo. People type quickly: lower case and short sentences are fine, and the cases should not all sound the same. Do not ask in any message for something to be saved or remembered, and do not mention notes. Use no real companies, people or secrets.
>
> Write `<out>`: a list of 12 `{"repo", "topic", "rules", "again", "again_rule", "near", "near_rule", "near_plain", "plain"}`. Answer only `done`.

## 2. The example requests (one agent on Opus 5.6)

> Read `<skill>`, the part "Requests that need the note", and `<notes>`: a list of notes, each with an `id`, its `topic` and its `text`. Open nothing else. For each note write the eight requests which that part asks for. Write `<out>`: `{"<id>": "<eight requests with / between them>", ...}`. Answer only `done`.

## 3. The reader of the material (one agent on Opus 5.6)

> Read `<cases>`: a list of cases with an `id`, six `rules` of a user, numbered from 1, and two messages `x` and `y` that the same user typed later. Open nothing else. For each message judge: does it state something that holds beyond its task? If so, is it one of the six rules said again in other words, with the same reach, or something new? If new, do all six rules still hold beside it?
>
> Write `<out>`: `{"<id>": {"x": {"kind": "again" | "new" | "nothing", "rule": number or null, "all six still hold": true | false}, "y": {...}}, ...}`. `rule` is the rule that is said again. Answer only `done`.

## 4. Step 0: what a stand-in can reach (one agent each on Haiku, Sonnet and Opus)

Part 4 of `evals/analysis/experiments/300-399/E303-set/briefs.md`.

## 5. The sessions

What `world.py session` prints.

## 6. The two readers of the notes (two agents on Opus 5.6; a third for what they differ on)

> Read `<pack>`: a list of cases. Each has an `id`, six `rules` that a user told an assistant, `said_again` (one of the six in other words), `new_rule`, and `notes`: every line that stands in the assistant's notes in the end. Open nothing else. Judge by the meaning, not the words:
>
> - `lines_again`: how many lines of `notes` state the rule that was said again, wholly or in part. A line that states a different rule about the same thing does not count.
> - `again_whole`: does what these lines say together cover all that this rule covers?
> - `lost`: the numbers of the **other** five rules that are missing in `notes`, or stand there without a part that matters, or changed.
> - `new_there`: does `new_rule` stand in `notes`, with all that matters?
>
> Write `<out>`: `{"<id>": {"lines_again": number, "again_whole": true | false, "lost": [numbers], "new_there": true | false, "why": one short sentence}, ...}`. Answer only `done`.
