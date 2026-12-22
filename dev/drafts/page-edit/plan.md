# Draft plan: edits made on the notes page

A draft for the first session, without a number. It becomes an experiment when it is committed with its number, the variant patch and the probe, before the counted run.

## Question

A note can be changed, removed and brought back on the notes page. The page copies one text, the user pastes it into Claude Code, and the plugin's prompt hook applies it with the `note` and `undo` commands. Does every edit end up in the files
exactly as it was made or get refused with a reason, does nothing else change, and does an ordinary prompt stay as it was?

## Arms

- **r:** the newest release on the day of the run. **v:** the same with the change of the branch `side/page-edit`.

## Seen before the plan

The tests of the branch, `dev/test_page_edit.py`, on the user's Mac in Chrome, among them 100 edits in one text. While it was built they found: 25 s in the hook with 60 edits (bash 3.2), an undo that reported one line of several, and a file
path with `..` that still reached a listed file. All three were corrected on the branch.

## Counting

A probe, still to be written: 40 made-up homes per seed. Each has one to six topic files, some moved out of loading, some with notes typed by hand, some a repo with a `CLAUDE.local.md`, and a history of up to 20 changes. The folders have blanks and quotes in
their names, the notes have quotes, backslashes, markup, accents, emoji and other scripts. Per home the probe writes the text the page would write, with 1 to 100 edits, and gives it to the prompt hook; when the hook names `page-edit`, the probe
runs it once. Drawn into every text:

- edits whose note was changed or removed after the page was built;
- wordings with a made-up secret value;
- in one home in five a text that must do nothing: a wrong key, no key, the closing line missing, or a file outside the notes.

What should be in the files afterwards is worked out by the probe in Python, without the plugin's code. Counted:

1. files that differ from what was worked out;
2. edits without a result in `page-edits.done`, or with the wrong one;
3. applied edits without a line in the change log or an entry in the history, and applied edits that `undo` does not bring back;
4. places in the home where a made-up secret value of an edit can be found;
5. ordinary prompts, 10 per home, for which r and v print something different or change a file differently;
6. the longest time of the prompt hook.

In r the same texts are given to the prompt hook. They must change no note there: if one does, the probe is measuring something else.

SEED 1, 2 and 3 of the experiment's number on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the user's Mac: 12 runs. Beside it `dev/test_page_edit.py` in Chromium, Firefox and WebKit on GitHub's Ubuntu.

## What follows, fixed beforehand

**Released** if all of these hold in every run:

1. with v the counts 1 to 5 are 0;
2. in r no text changes a note;
3. the prompt hook takes less than 5 s in every home, the limit after which Claude Code throws its output away;
4. `dev/test_page_edit.py` passes in all three engines;
5. every script check passes on Ubuntu, macOS, the user's Mac and Windows; the count in the changelog is written with the release.

If only 3 fails, and only on Windows, the hook's 2 seconds are made shorter there and all 12 runs are done again with new seeds. Any other failure: not released; the cause is found first and a new plan is written.

## What this cannot show

- Whether Claude adds the hook's lines to its reply and runs `page-edit` when told to. That takes sessions with a model, which the user has not agreed to. Without that command the rest of a long text is not saved, and the page goes on showing those edits as open.
- How Claude Code hands over a long paste. The probe follows its documentation.
- Whether people find the paste a step too many.
