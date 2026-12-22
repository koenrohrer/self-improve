# Texts for the release

## CHANGELOG.md

```
## 0.2.N
You can now change, remove and undo notes on the notes page itself.

- **What it was.** The page only showed your notes. To change one you copied a request, pasted it into Claude Code, typed the new wording, and did that again for the next note.
- **Now** you open a note on the page and press Change or Remove, or Undo next to a recent change. The page shows it at once and marks it "not saved yet". When you are done, press Copy and paste the text into Claude Code: one paste for all your edits. The page then shows by itself what was saved.
- **Why the paste.** A page in a browser cannot write to your files, and that protects you. Nothing runs in the background and nothing leaves your computer before you paste.
- **What is refused.** A wording that looks like a password or key, and a note that was changed somewhere else since you opened the page. The page says why and keeps what you wrote so that you can try again. An edit goes through the same secret check, change log and undo history as any other note.
- **A text from someone else does nothing.** Your page puts a random key into the text it copies. A text that only looks like it is not carried out.
- **The evidence.** Experiment NNN on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, three seeds each. (Counts from the run.)
- **Not covered.** Adding notes or changing skills on the page. A page built without Git Bash on Windows keeps the old way. No session with a real model was run: with more than about 12 edits, or fewer on a slow computer, Claude has to run one short command, and whether it always does was not counted. On Windows a list of 100 edits can need a second paste. Edits that were not saved stay open on the page.
- Script checks: (count).
```

## README.md (one word less than before; with the 899 of `READY.md` that is 898)

Old: ``| `/self-improve:notes-page` | Everything it knows, on one page. |``
New: ``| `/self-improve:notes-page` | Everything it knows, on one editable page. |``

Old: `Open one to see where it came from, or to copy a request that changes it.`
New: `Open one to see where it came from, or to change or remove it.`

## docs/reference.md

Old: `| notes-page | Builds one HTML page of everything saved and opens it in your browser. Once the page exists, a hook rebuilds it at the end of any turn that changed a note, a skill or the log. |`
New: `| notes-page | Builds one HTML page of everything saved and opens it in your browser, where notes can be changed, removed and undone. Once the page exists, a hook rebuilds it at the end of any turn that changed a note, a skill or the log. |`

Old: `Each note has buttons that copy a removal or change request to paste back into Claude Code.`
New: `Open a note to change or remove it, or undo a recent change. The page marks each edit "not saved yet". Copy puts all of them into one text; paste it into Claude Code, and the plugin saves them after the secret check. A note that was changed somewhere else in the meantime is left alone, and the page says so.`

In the description of the picture `notes-list-light.png`, old: `Below it are three buttons: Copy change request, Copy removal request, Copy note.`
New: `Below it are three buttons: Change, Remove, Copy note.`

Old: `<p align="center"><em>An open note: who it came from, the command that proves it, and buttons that copy a request to remove or change it.</em></p>`
New: `<p align="center"><em>An open note: who it came from, the command that proves it, and buttons to change or remove it.</em></p>`

Under the row of `~/.claude/self-improve/notes.html`, three new rows:

```
| `~/.claude/self-improve/page.key` | A random key that your notes page puts into the edits it copies, so that a text from elsewhere is not taken for one. Safe to delete: a new page gets a new one. |
| `~/.claude/self-improve/page-edits.done` | What came of each edit made on the page: a number, and "ok" or the reason it was refused. No note text. |
| `~/.claude/self-improve/page-edits.md` | Edits from the page that wait for the one command that saves them. Gone afterwards. |
```

The four pictures `assets/notes-*.png` have to be made again: `python3 dev/mock_shots.py` (needs Pillow, Playwright and Chrome). It was not run.

## docs/limits.md

New line, under the one that starts with "The notes page is built by the bash helper script":

`- **Editing on the notes page (0.2.N).** It takes one paste into Claude Code, because a page in a browser cannot write files. You can change, remove and undo notes there, not add them and not change skills. The hook saves for about two seconds; what does not fit waits for one command that Claude is asked to run, and with more than 12 edits all of them wait. If that does not happen, the edits stay open on the page. On Windows 100 edits took one or two pastes. A tab that is closed forgets edits that were not saved, and asks first if they were not copied. Pages built without Git Bash on Windows keep the buttons that copy a request. Not tried: a session with a real model, the real Safari, a screen reader.`

## dev/IMPROVEMENTS.md

Old: `| 28 | Edit on the notes page | view and copy | change, remove and undo on the page reach the files through the guard and the log; works offline; no server left running | open |`
New: `| 28 | Edit on the notes page | view and copy | change, remove and undo on the page reach the files through the guard and the log; works offline; no server left running | **done** in 0.2.N (experiment NNN) |`

New row (the number is yours): `| .. | The last letter in the change log on Windows | a note that ended in "נ" (its last byte is A0) lost that byte in its log line; the note was right; other such letters were not tried | the log line has the letter, on all four systems | open |`

## dev/RELEASING.md

Old: ``    `python3 dev/test_page.py` when the notes page changed.``
New: ``    `python3 dev/test_page.py` and `python3 dev/test_page_edit.py` when the notes page changed.``

## An older fault in plugin/hooks/si.sh, not part of the patches

With `LANG=en_US.UTF-8` the bash of a Mac (3.2) counts U+200B to U+200E, U+2060, U+00AD and U+0085 as `[[:cntrl:]]`, and `jstr` puts a blank there. The page then shows a family emoji as two people, and changing that note on the page saves the blank. `dev/test_page.py` fails one check for it ("unicode: every character survives") on GitHub's macOS with that language, 801 of 802; the base builds the same wrong page. The other places with `[[:cntrl:]]` do not change what is saved from the page.

Old: ``  v="${v//[[:cntrl:]]/ }"``
New: ``  [[ $v == *[[:cntrl:]]* ]] && { local LC_ALL=C; v="${v//[[:cntrl:]]/ }"; }      # as bytes: in UTF-8 the bash of a Mac counts the joiner of an emoji as a control character``

Tried on this Mac with six notes in both languages: all six come out right. The full checks were not run with it.
