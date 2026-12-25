# Texts for the release

## If all conditions hold

### Changelog

> ### When the plugin asks before saving: what you said last counts
> - **What was wrong (0.2.136 and before).** An earlier yes, or your request, could still count after you had taken it back: with the no behind the request ("forget the note about the gateway. Actually no, keep it"), behind more than 20,000 characters, with a curly apostrophe ("don’t"), or behind a "<". What you typed while Claude was working was not read at all. "Undo" could bring back a line you had told and then removed without your word, a new skill could be kept in the turn that showed it, and another session could send edits as if they came from your notes page.
> - **Now** your latest words decide, also those you type while Claude is working, and a no in them beats a yes. Only a message from a person can agree. A plain yes, "forget the note about ..." and "undo that" work at once, as before.
> - **You are asked once more** when your message is longer than 20,000 characters, when a request also has a no to something else ("Don't run the tests"), or when the new wording has one ("never on Fridays").
> - **The evidence.** <the numbers of the counted run>
> - **Not covered.** <what is left of "Not tested" in the plan>

### docs/limits.md, behind the sentence of experiment 294

> A no counts wherever it stands in your latest message, and also when you type it while Claude is working (since <version>, experiment 299). It has to be in words the script knows, in English, German or French; "let me think about it" is not one of them. A message of more than 20,000 characters, or one with a no to something else in it, is asked about once more.

### dev/IMPROVEMENTS.md, rows 65 to 71

> **done** in <version> (experiment 299), by script; no session with the real app

## If a condition does not hold

Nothing goes out: no changelog entry, and docs/limits.md names the faults of the plan as known. dev/IMPROVEMENTS.md, rows 65 to 71: open, "a repair was tried and did not hold (experiment 299: <the condition, with its number>)".

## README.md

Nothing.
