# Editing on the notes page: the ways, and the one that was built

For item 28 of `dev/IMPROVEMENTS.md`. Compared on 2026-12-21, before the code; the measurements at the end came after it.

## The hard part

The page is a file, opened as `file://`. A browser gives such a page no way to write the notes and no way to start a program, and that is right:
otherwise any downloaded page could do it. So something outside the browser has to take the edits over. The question is what, and what the user has to do for it.

## The ways compared

| Way | What the user does | Browsers | Offline | What an attacker could do |
|---|---|---|---|---|
| **A. One copied text, pasted into Claude Code; the plugin's prompt hook applies it by script** | edit, press Copy, paste, Enter | all: copying works from `file://`, with a fallback | yes: the hook runs on this computer before anything is sent | a text pasted from elsewhere could imitate it, unless it has to carry something only the real page knows |
| B. The same text, applied by Claude | the same, and wait; Claude types every line again | all | no: needs the model | the same; and a line can be typed wrong (100 edits are about 40 KB) |
| C. The browser's own file access | pick the folder `~/.claude` (hidden in the picker of a Mac), allow it, again after a restart | Chrome and Edge only | yes | the page may write the whole folder, past the guard, the log and the history |
| D. A file in the downloads folder, picked up at the next session start | save, start a session, say yes | all, Safari may ask | yes | every website can put a file with that name there; the question at the start is the only protection, and the folder is a guess |
| E. A helper that listens while the page is open | start it, allow it | all | yes | every website the user visits can talk to it; bash cannot listen without another program; it stays when the page is not closed properly |
| F. A link that opens Claude Code with the text filled in (`claude-cli://open?q=...`) | edit, press, allow, Enter | all with the handler registered | the link yes | the same as A; opens a new terminal window each time, 5,000 characters at most, not in the desktop app |

C goes past the guard, D and E open a door for every website, B depends on a model copying exactly. F saves the paste, but it is a shorter road to A, not
another way: it needs the same text and the same hook. It was left out because it cannot be tried here without starting a Claude session.

**Chosen: A.** Fewest steps that work in every browser, and the only one where the existing `note` and `undo` code does all the writing without a new door.

## What was measured first

- One change through `si.sh note` takes about 0.33 s on the owner's Mac (10 changes, 3.3 s, the machine was busy), nearly all of it the secret guard, which is started four times per change.
- The prompt hook is stopped after 5 s (`hooks.json`), and what it printed is then thrown away.

So 100 edits do not fit in the hook. It applies edits for 2 seconds, which is enough for the usual few, and puts the rest into `~/.claude/self-improve/page-edits.md`. With more than 12 edits it applies none and puts all of them there: the command is needed anyway, and on Windows both together took up to 5.3 s. It then tells
Claude to run one short command, `si.sh page-edit`, which applies them from that file. Claude never types a note again. If the guard finds something in the rest, the edit it objects to is found by halving and dealt with at once, and the others wait. What the hook has no time to look at stays open on the page.

## How it holds together

- **The page is where open edits live.** It shows them at once, marked "not saved yet", and keeps them in `sessionStorage`: they survive the page's own reload and end with the tab. (`localStorage`
  would be shared, in Chrome, with every other local file the user opens.) A tab with edits that were not copied asks before it closes.
- **An edit is done when the script says so.** The script writes the number of each edit and what came of it to `page-edits.done`, and the rebuilt page reads it. A saved edit goes from the list; a refused one stays, with the reason and the user's wording.
- **The whole old line travels with each edit.** The script looks for exactly that line in the file; tabs, control characters and runs of blanks count as one blank, because the page's data and a terminal's paste
  both change those. No such line, or two of them: refused, and the page shows the edit with what was meant. An undo carries the lines of the change as well, so a number that has come to mean something else does nothing.
- **Which file:** never the path from the text. The script compares it with the files it would show on a page itself, and passes on its own name for the one that is equal.
- **The key.** The first page build writes a random key to `~/.claude/self-improve/page.key` and into each page. The text has to carry it. A web page, an email or a log file that imitates the text does not know it, also when the
  user pastes it or another session sends it (the prompt hook runs for those too). The key is not in `notes.stamp.js`, which other local pages can load. It allows nothing but changing, removing and undoing notes.
- **The text is all or nothing:** it ends with a closing line, and without that line, when a paste was cut, nothing is applied.
- **Notes without a source** (typed by hand) are listed on the page, so they can be edited there. The `note` command only knows lines with a source; `is_fact` in `si.sh` has a switch that `page-edit.sh` sets for its own run. In a `CLAUDE.local.md` only lines with a source count, as on the page.
- **After a security review of the branch:** an undo leaves a `CLAUDE.local.md` alone that git tracks by now, as a change and a removal do (the command `si.sh undo` does not look at that); the page file, which has the key in it, is readable for its user only; and what the page finds in the tab's storage is made one line
  per field, so that another local file opened in the same tab cannot hide a second edit in the copied text.
- **Asking first:** the edit is the user's own, so it is applied in ask mode and while saving is paused, as the page's copied requests always were. Since experiment 235 the note command wants the user's answer in ask mode before it changes a line they told; `page-edit.sh` gives it, and only for a text with the key. So that a session cannot write that answer itself, `own.sh` refuses it in ask mode when a session writes `page-edits.md` or reads `page.key`.
- **Pages without a key** (built by PowerShell or by hand, where no hook runs) keep the two buttons that copy a request for Claude.

- **A wording the guard refuses** is shown on the page as refused and taken out of `sessionStorage`; it is not in the log, the history, `page-edits.done` or `page-edits.md`.

## Measured with the code

On the owner's Mac, which was busy with other work:

- The hook with a pasted text: 0.41 s for 5 edits, 1.8 s for 60 and for 100. (That was before long lists were left to the command; since then a text of 100 takes about 1 s in the hook, on GitHub's Windows up to 3.6.) For 100 edits `page-edit` took 10 to 24 s, on GitHub's Windows up to a minute. The first version took 25 s for 60 edits, because bash 3.2 is slow at escaping
  one long text; it is escaped line by line now.
- An ordinary prompt, 60 runs of each version in turn, median: 25.6 ms before and 25.4 ms after; with 20 KB of text 135.1 and 133.2 ms. What the hook prints is the same.
- The page template: 120,182 bytes before, 130,436 after. The existing check allows 130,734, so the next addition to the page needs room made for it.

## What it does not do

- It does not add notes, and it does not change skills.
- It does not save without the paste. A browser cannot be made to, and that is the point of the protection.
- In Codex and Copilot there is no hook that takes the text.

## Not tried

- A real paste into Claude Code. The tests give the hook the same JSON that Claude Code's documentation describes, with and without the `<pasted_content>` lines around the text.
- What Claude does with the hook's text: that it adds the lines, and runs `page-edit` once when told to.
- The real Safari and Edge. The tests pass in Firefox and WebKit on GitHub's Ubuntu (`PAGE_BROWSER=firefox` or `webkit`).
- A screen reader. The tests look at roles, names, focus and the live region.
