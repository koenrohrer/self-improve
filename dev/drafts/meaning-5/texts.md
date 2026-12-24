# Texts for both outcomes

`<...>` is filled in from the counted run: `judge.py` prints most of it, `beside` is in the logs. The README needs no change, nor do the skills and `docs/reference.md`: what Claude is asked to write and what is kept stay the same.

# A. If every condition holds

## CHANGELOG.md

List: `- More of your saved notes are found when you say it in other words.`

### More of your saved notes are found when you say it in other words
- **What was.** When you have many notes, the older ones wait outside until a request needs them. Since 0.2.133 Claude writes eight example requests beside each note, and a request that sounds like them brings the note up. About three in ten that needed a note still did not get it.
- **Now** the words of these examples are weighed differently: very rare words count less against the others, and a topic is judged by its best note and a little by its others. Of 100 requests that share no word with their note, <t found, opus> bring it up with examples by Opus and <t found, sonnet> with Sonnet's; on the same requests it was <r found, opus> and <r found, sonnet>.
- **Ordinary requests do not bring up more notes than before.** Of 200 of them, <t single, opus> and <t single, sonnet> bring up a note they do not need, before <r single, opus> and <r single, sonnet>; of 100 long ones, <t six, opus> and <t six, sonnet>, before <r six, opus> and <r six, sonnet>. When a request does need a note, one that does not belong came up in <t beside, opus> and <t beside, sonnet> of 100, before <r beside, opus> and <r beside, sonnet>.
- **Nothing to do for you.** Your notes keep the examples they have, and they work better at once.
- **With fewer topics, or when you ask about something you have no notes on,** a note that does not belong comes up a little more often than before: with 5 to 20 topics outside the session in 122 of 2,880 such requests, 70 before. With three topics somewhat fewer notes are found than before (118 and 133 of 244).
- **The evidence.** Experiment <number>, on Windows Server 2025, Ubuntu 26.04 and macOS 15, by script. It was the third try on requests that had not been tried before. The two tries before (experiments 272 and 273) were of a form with twelve examples and failed; this form was seen there on the side. Over all three sets it found <312 + t found, both> of 600, and 0.2.134 <277 + r found, both>.
- **Not covered.** All notes and requests were made up by two models, in English. Claude's examples fit requests by the same model best: of 100 requests by another model <t second, opus> and <t second, sonnet> bring up their note. No session with a real model was run, so it is not known whether Claude writes examples this good while it is busy with your work.

## docs/limits.md, "Many topics"

Replace from "69 of 100 requests that share no word" to "16 and 13 of 50.":

> <t found, opus> of 100 requests that share no word with their note with examples by Opus, <t found, sonnet> with Sonnet's, <found without words> without (experiment <number>, by script, no sessions). Of 200 ordinary requests <t single, opus> and <t single, sonnet> brought up a note they do not need, <single, without words> without examples; in a long request that is more frequent, <t six, opus> and <t six, sonnet> of 100. When you ask about something you have no notes on, a note on another topic comes up more often than with 0.2.134: in 122 of 2,880 requests that needed none, 70 before (5 to 20 topics).

## dev/IMPROVEMENTS.md, row 7, last column

`**done** in 0.2.135 (experiment <number>): <t found, opus> and <t found, sonnet> of 100 found, <r found, opus> and <r found, sonnet> with 0.2.134 on the same requests; wrong notes <r wrong, both> and <t wrong, both>. It was the third held-back set; two with twelve examples failed (272, 273). Open: whether sessions write examples this good`

# B. If any condition fails

## dev/IMPROVEMENTS.md, row 7, last column

`**closed, not reached.** Better since 0.2.133 (experiments 262, 265, 267). Two more forms failed: twelve examples and a new weighing found 76 and 72, then 72 and 63 of 100 (272, 273); the new weighing with the eight examples <t found, opus> and <t found, sonnet> (<number>, failed <conditions>). 0.2.134 found 69 and 68, 73 and 67, <r found, opus> and <r found, sonnet> on the same requests, and stays as it is`

No line in CHANGELOG.md, `docs/limits.md` stays, and neither patch is taken over. The set stays with the record: it is used up and may serve to tune something else.

# The two counts of s, as experiments 272 and 273

> **Experiments 272 and 273: twelve example requests for each note, and a new weighing of their words. Not released.** Both counted the same plugin (`b929eb45`) against 0.2.134 (`ddf8f833`) under the same eleven conditions, each once, on a held-back set of its own, in nine jobs on three systems, without a session. In 272 (seeds 8101 to 8103, [run](https://github.com/koenrohrer/self-improve/actions/runs/51371920217)) it found 76 of 100 notes with examples by Opus and 72 with Sonnet's, against 69 and 68. It missed two conditions: wrong notes rose from 13 to 14, and one check on Windows failed on its own time limit, in code the change does not touch. The first set was used up by then, so a fresh one was written, with the plan and the plugin unchanged. In 273 (seeds 8201 to 8203, [run](https://github.com/koenrohrer/self-improve/actions/runs/51383633111)) it found 72 and 63 against 73 and 67, and with requests by the second writer 49 and 55 against 55 and 64; conditions 1 and 6 failed, the other nine held. Over both sets it found 283 of 400 against 277, and brought up a note for 26 of 800 ordinary requests against 46: it is quieter, and it does not find more. The gain of 14 and 13 seen on the set it was built on was fitted to that set. An arm that was there to protect older notes, the new weighing with eight requests, found 312 of 400; it became the last candidate for item 7. Plan, probe, judge and both sets are in `dev/drafts/meaning-4/` on the branch `side/meaning-4`.
