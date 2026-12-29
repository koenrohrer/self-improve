# "Remember that ..." in the threads of a claude.ai project (row 149)

**Recommendation: leave it as it is.** The plugin can't tell typed words from pasted words there, so a repair would loosen ask mode's lock.
Nothing under `plugin/` is changed. The cost of leaving it is one extra yes for each such note.

## The bar, from the brief

Only words the user really typed may count as a yes. Text from another session, a tool, a pasted block or a made-up wrapper may not. If the hook
can't tell them apart safely, it stays as it is.

## What was seen

Real messages of one project were read on 2026-12-29; the forms in `probe.py` copy their shape with made-up content.

- A message reaches the hook inside a `<wake>` text, so it doesn't begin with "remember that".
- A strict reader of the whole text (`strict` in `probe.py`) turns away notes from other Claudes, notices of the app and tapped cards.
- **A tapped card also says `from="human" trust="principal"`,** though another Claude wrote its text. Reading only those two words would be wrong.
- **No mark of a paste was found.** A long message that by its form was pasted had none in the project's store. How it looked in the hook's
  own input was not seen. In a terminal, Claude Code does mark a paste, and row 145 relies on that.
- The store has a field that says a person typed the message. It isn't in the text, and nothing seen shows that the hook gets it.
- In the cloud thread looked at, there was no session record on disk. Without one, `ok_given` can't compare the note with the user's words, so
  a wrong yes would let any note through.

## By script

`python3 dev/drafts/project-wrapper/probe.py`, released code of `ab433d38`, bash only, no model:

- "remember that ..." is saved at once only when typed in a terminal, with and without a session record.
- The strict reader takes "typed in a project" and "pasted in a project" alike. The two are the same text, so no reader of that text can part them.

No repair was put into the plugin, so there is no PowerShell run either: the bar fails before the language matters.

## If the owner accepts pastes

Then this would newly count as a yes: any message sent from the user's own account in a project that begins with "remember that ...", **also when
its words were pasted from a mail, a page or another chat**. Notes of other Claudes, tapped cards and notices would still not count. `own.sh` would
have to change too, because it skips messages that begin with `<`.

## What would reopen it

Claude Code gives the hook a mark for typed words or for pastes in project messages.
