# Texts for the release

`<...>` is filled in from the counted run (`judge.py` prints all of it). NNN is the experiment's number. The README needs no change.

## CHANGELOG.md

List: `- Many more of your saved notes are found when you say it in other words.`

### Many more of your saved notes are found when you say it in other words
- **What was wrong.** When you have many notes, the older ones wait outside until a request needs them. Since 0.2.132 a request that uses none of the note's words can bring it up too, but fewer than half of them did.
- **Now** Claude writes eight example requests when it saves a note: how somebody would ask who needs it and has forgotten it. Your requests are compared with the words of those, and a word that belongs to few of your topics counts more than one that belongs to many. Of 100 requests that share no word with their note, <s found, opus> bring it up with Opus's examples and <s found, sonnet> with Sonnet's; it was <r found, opus> and <r found, sonnet>.
- **Long requests are left alone more often.** With 0.2.132 a long request about something else brought up a note nearly every time. Of 50 such requests, <s six, opus> and <s six, sonnet> do now, <r six, opus> and <r six, sonnet> before. Of 200 shorter ones it is <s single, opus> and <s single, sonnet>, <r single, opus> and <r single, sonnet> before.
- **Your older notes** get their example requests at the next notes check, 40 at a time. The words that 0.2.132 put beside a note go on working until then.
- **What it costs.** Claude writes about 450 characters more for each note it saves, 310 before. Requests are not slower.
- **The evidence.** Experiment NNN, on Windows Server 2025, Ubuntu 26.04 and macOS 15, with notes and requests that the session which built it had not tried.
- **Not covered.** All notes and requests were made up by two models. Claude's examples fit requests by the same model best: of 100 requests by another model <s second, opus> and <s second, sonnet> bring up their note. No session with a real model was run, so it is not known whether Claude writes examples this good while it is busy with your work.

## docs/limits.md, "Many topics"

Replace from "Since 0.2.132 Claude keeps a few other words" to the end of the item:

> Since 0.2.133 Claude writes eight example requests beside each note it saves, and a request that uses their words finds the note too: <s found, opus> of 100 requests that share no word with their note with examples by Opus, <s found, sonnet> with Sonnet's, 2 without (experiment NNN, by script, no sessions). Of 200 ordinary requests <s single, opus> and <s single, sonnet> brought up a note they do not need, <without words> without examples; in a long request that is more frequent, <s six, opus> and <s six, sonnet> of 50. Where all notes of a topic have examples, its bare name is not enough: other words of the topic have to be in the request. Notes from before 0.2.133 get examples from the notes check, 40 at a time. Whether a session writes examples as good while it is busy has not been measured.

## docs/reference.md

Done on the branch: the row of `related.txt`.

## dev/IMPROVEMENTS.md, row 7, last column

If condition 1 holds: `done in 0.2.133 (experiment NNN): <s found, opus> and <s found, sonnet> of 100 found, 53 and 42 before; wrong notes did not rise. Open: whether sessions write examples this good`

If only condition 1 fails: `open: better in 0.2.133 (experiment NNN): <s found, opus> and <s found, sonnet> of 100 found, <r found, opus> and <r found, sonnet> with 0.2.132 on the same requests; wrong notes did not rise`
