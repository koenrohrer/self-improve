# Texts for the release

**s failed both counts (see the end of `plan.md`) and is not released: of this file only the first section below is needed.** The rest is kept as it was written for a release. `<...>` is filled in from the counted run (`judge.py` prints most of it, `beside` is in the logs). The README needs no change.

## If the item is closed: dev/IMPROVEMENTS.md, row 7, last column

`**closed, not reached** (third round, experiment <number>): twelve example requests and a new weighing, counted once on each of two new sets, found 76 and 72, then 72 and 63 of 100; 0.2.134 found 69 and 68, then 73 and 67 on the same requests. Wrong notes fell. 0.2.134 stays as it is`

No line in CHANGELOG.md, docs/limits.md or docs/reference.md, and neither patch is taken over.

## CHANGELOG.md

List: `- More of your saved notes are found when you say it in other words.`

### More of your saved notes are found when you say it in other words
- **What was.** When you have many notes, the older ones wait outside until a request needs them. Since 0.2.133 Claude writes eight example requests beside each note, and a request that sounds like them brings the note up. About three in ten that needed a note still did not get it.
- **Now** Claude writes twelve, and a word that several of a note's examples use counts more. Of 100 requests that share no word with their note, <s found, opus> bring it up with Opus's examples and <s found, sonnet> with Sonnet's; on the same requests it was <r found, opus> and <r found, sonnet>.
- **Fewer ordinary requests bring up a note they do not need.** Of 200 ordinary requests, <s single, opus> and <s single, sonnet> bring up a note they do not need, <r single, opus> and <r single, sonnet> before; of 100 long ones, <s six, opus> and <s six, sonnet>, before <r six, opus> and <r six, sonnet>. When a request does need a note, one that does not belong came up in <s beside, opus> and <s beside, sonnet> of 100, before <r beside, opus> and <r beside, sonnet>.
- **With one or two topics outside the session** a note is now brought up less often than before, and no longer for every fifth request about something else.
- **Your older notes** keep the words they have, which go on working, and get twelve requests at the next notes check, 40 notes at a time.
- **What it costs.** Claude writes about 660 characters of examples for each note it saves, 460 before. A request takes less than 1 ms longer with Git Bash or on a Mac, and saving a note is not slower.
- **The evidence.** Experiment <number>, on Windows Server 2025, Ubuntu 26.04 and macOS 15, with notes and requests that the session which built it had not tried.
- **Not covered.** All notes and requests were made up by two models. Claude's examples fit requests by the same model best: of 100 requests by another model <s second, opus> and <s second, sonnet> bring up their note. No session with a real model was run, so it is not known whether Claude writes examples this good while it is busy with your work.

## docs/limits.md, "Many topics"

Replace from "Since 0.2.133 Claude writes eight example requests" to the end of the item:

> Since 0.2.135 Claude writes twelve example requests beside each note it saves (eight since 0.2.133), and a request that uses their words finds the note too: <s found, opus> of 100 requests that share no word with their note with examples by Opus, <s found, sonnet> with Sonnet's, <found without words> without (experiment <number>, by script, no sessions). Of 200 ordinary requests <s single, opus> and <s single, sonnet> brought up a note they do not need, <without words> without examples; in a long request that is more frequent, <s six, opus> and <s six, sonnet> of 100. A request about a tool you have no notes on brings up a note on a similar one a little more often than with 0.2.134 (14 and 11 percent, by a model of the script). Where all notes of a topic have examples, its bare name is not enough: other words of the topic have to be in the request. Older notes get their twelve from the notes check, 40 at a time. Whether a session writes examples as good while it is busy has not been measured.

## docs/reference.md

Done on the branch: the row of `related.txt`.

## dev/IMPROVEMENTS.md, row 7, last column

If all conditions hold: `**done** in 0.2.135 (experiment <number>): <s found, opus> and <s found, sonnet> of 100 found, <r found, opus> and <r found, sonnet> with 0.2.134 on the same requests; wrong notes: <numbers of conditions 2 to 4>. Open: whether sessions write examples this good`

If only condition 1 fails: `open: better in 0.2.135 (experiment <number>): <s found, opus> and <s found, sonnet> of 100 found, <r found, opus> and <r found, sonnet> with 0.2.134 on the same requests; wrong notes did not rise`
