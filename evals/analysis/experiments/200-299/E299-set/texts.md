# Texts for the release

## If all conditions hold

### Changelog

> ### When the plugin asks before saving: what you said last counts
> - **What was wrong (0.2.136 and before).** An earlier yes, or your request, could still count after you had taken it back: with the no behind the request ("forget the note about the gateway. Actually no, keep it"), behind more than 20,000 bytes, with a curly apostrophe ("don’t"), or behind a "<". What you typed while Claude was working was not read at all. After a no, a yes to something else could be taken for a yes to the change, and a plain no to a note that was proposed did not stop it from being saved. "Undo" could bring back a line you had told and then removed without your word, a new skill could be kept in the turn that showed it, and another session could send edits as if they came from your notes page.
> - **Now** your latest words about it decide, also those you type while Claude is working. A no in words the script knows beats a yes, and holds until Claude asks about it again and you agree. Only a message that Claude Code marks as a person's, or does not mark at all, can agree. A plain yes, "forget the note about ..." with or without an ordinary reason, and "undo that" work at once.
> - **You are asked once more** when your message is longer than 20,000 bytes (about as many English letters, fewer in other scripts), when a request also has a no to something else ("Don't run the tests"), when the new wording has one ("never on Fridays"), when a yes has a condition ("yes, if Dana agrees"), and with some reasons that may also mean a no.
> - **The evidence.** <the numbers of the counted run>
> - **Not covered.** The script goes by a list of words in English, German and French: a no in other words can be missed (<n of m> of unseen ones in the count). Edits from the notes page are not taken from other sessions in the forms we know; other forms may exist. <what else is left of "Not tested" in the plan>

### docs/limits.md, behind the sentence of experiment 294

> A no counts wherever it stands in your latest message, and also when you type it while Claude is working (since <version>, experiment 299). It holds until you are asked about the same thing again. This goes for new notes, removals and skills, as long as Claude Code's record of the session can be read. The no has to be in words the script knows, in English, German or French; in a count with phrases it had not seen <n of m> were missed. A message of more than 20,000 bytes, or one with a no to something else in it, is asked about once more.

The point "In ask mode the note command checks for your yes, and cannot tell it from a no" becomes: "... checks for your yes. A no in words it knows is refused (since <version>); any other message after a proposal, such as a question or a change of subject, still opens it, and whether you agreed is then read by Claude alone." Its sentence on experiment 269 stays.

### dev/IMPROVEMENTS.md, rows 65, 66 and 67 (added by the release texts of 0.2.136)

> **done** in <version> (experiment 299), by script; no session with the real app

## If a condition does not hold

Nothing goes out: no changelog entry, and docs/limits.md names the faults of the plan as known. dev/IMPROVEMENTS.md, rows 65, 66 and 67: open, "a repair was tried and did not hold (experiment 299: <the condition, with its number>)".

## README.md

Nothing.
