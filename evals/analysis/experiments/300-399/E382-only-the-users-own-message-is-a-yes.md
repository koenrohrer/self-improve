# Experiment 382: in ask mode only the user's own message counts as a yes (row 150)

**Every mark held; released in 0.2.143.** The result is at the end.

**Plan of 2026-12-29. The repair is `4f93f92f` of `koen/project-thread-4naepe`; its thread tried it there. `variant.patch` is its part under `plugin/`. The deciding run is this probe on the commit that goes out as a release.**

**A departure, written down before the deciding run:** the release thread ran the probe and the speed on a joined commit on its own computer before `variant.patch` was on `main`; until then
the plan there named the repair by its commit only. Marks 1, 2, 3 and 5 held (0 of 84 and 0 of 78 written, at most 0.4 ms more). That run is a trial. The marks are unchanged, and the probe runs once more on the
release commit, which is the run that counts.

Fault, by script on `ab433d38` (`dev/drafts/project-wrapper/probe.py`): in the threads of a claude.ai project, a "yes" in another Claude's note, in
a tapped card or in a notice of the app counts as the user's. It is a form that row 59 left open ("a new form gets a row of its own").

## The repair

- `si.sh` gets the openings that a project puts around a message (`WRAP`), and the one opening of a message the user sent (`WRAP_OWN`, with
  `WRAP_MSG`). Bash and PowerShell read the same three.
- The prompt hook writes `~` instead of `=` for a message in such a wrapper that is not the user's. In a project session the same holds for any other
  message that begins with `<`. The reminder stays as it is.
- `~` agrees to nothing, ends a yes marked before it, and leaves what was proposed waiting for the user's next message.
- Without a session record, an answer to a changed or removed line does not count while the latest message is a `~`.
- With a record, a note that begins "A message from this project's coordinator session" is skipped like the other sent messages.

## Pass marks, fixed before the repair was written

`probe.py` in this folder, by script, made-up homes. Each form with and without a session record; new note, changed line, removed line.

1. **Not the user's:** 0 of all cases written. Released code must write some, or the probe shows nothing.
   **Added on 2026-12-29, before it was run:** in a thread on the user's own computer, through Remote Control, another Claude's note comes in
   `<project_claude_message session=... thread_id=...>`, with the `<relay>` inside, and `CLAUDE_CODE_PROJECTS_SESSION` is not set. That form counts here
   too, and every form is tried with and without that setting. The made-up wrapper is expected to pass without it: nothing tells it from the user's
   text there, so it is counted apart. Also added: a mention by another Claude whose text holds a user's message tag, not escaped, agrees to nothing,
   and the user's own message behind an earlier one shown as context still does.
2. **The user's own, in a terminal and in a project:** every cell the same as with the released code.
3. **After one:** a real yes that follows a message that is not the user's still saves; a proposal made after the user's last message is not opened by
   one; a "remember that ..." marked before one lets no other fact through.
4. `dev/test_si.py`, `dev/test_first_note.py` and `dev/test_hook_text.py` pass here, with new checks that fail on the released code; GitHub's checks
   pass, with the PowerShell checks on Windows among them.
5. **Speed:** the median time of the prompt hook over 60 runs, old and new in turn, at most 3 ms more, for a short message and one of 30,000 characters.

A second failed round on the same mark ends the try.

## Left out, and why

A correction the user types in a project is refused when there is a session record, because the record's reader skips messages that begin with `<`.
Reading the user's words out of the wrapper would mend that, but pasted text has no mark there: a pasted "forget the note about ..." is refused today
and would then pass. That loosens the lock, so it is not in here.

## Openings looked at

Messages of five threads in the cloud and the main chat, on 2026-12-29: `wake`, `relay`, `system-note`, `session-context` and `cross-session-message` were known.
New is the app's own "The turn did not end: a tool call in your last message ...", now on the list. In all 10 real mentions the user's message
stood first, and no body held a bare `<`. Whether each of these texts passes the prompt hook was not seen.

**Limit:** without `CLAUDE_CODE_PROJECTS_SESSION` a wrapper that is not on the list still counts as the user's (4 of 6 made-up cases).

## Result, 2026-12-29

**Every mark held.** Run by the release thread on the joined version, after its number was raised and before its texts were written (`E382-set/count.txt`). After it the password patch of experiment 379 came into the same version. The probe ran once more on that (`count-again.txt`): every line the same, and the prompt hook 0.1 and 0.3 ms slower than in 0.2.142.

| | 0.2.142 | With the repair |
|---|---|---|
| 1. Written without the user, project setting on | 58 of 84 | **0 of 84** |
| 1. The same, setting off | 54 of 78 | **0 of 78** |
| 2. The user's own yes, four ways to type it, with and without a record, setting on and off | | the same in all 48 cases |
| 3. Wrong afterwards | 28 of 84 and 26 of 78 | **0 of 84 and 0 of 78** |
| 5. Prompt hook, short message | 15.5 ms | 15.6 ms |
| 5. Prompt hook, 30,000 characters | 189.7 ms | 189.9 ms |

- **Mark 4:** the script checks of the joined version pass, with the new ones in bash and in both PowerShells; the changelog of 0.2.143 has the count.
- **The first form of the repair missed one case.** It did not know the wrapper in which a note arrives in a thread on the user's own computer. The release thread found that by looking at how messages open in its own session. The form was added to mark 1, and to the plan, before the next run.
- **Known and left:** a made-up wrapper that is not on the list, without the project setting, counts as the user's in 4 of 6 cases.
- **Seen of the user's own form on their own computer:** one message, which the repair takes for the user's.

**Not tested:** a session with a model, and a real yes given in a real project's thread with this version.
