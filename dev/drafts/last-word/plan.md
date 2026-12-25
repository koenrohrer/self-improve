# Experiment 299: what the user said last counts

Draft. Written on 2026-12-25, before any counted run. The points marked "review" were found by a review of the first draft of the change, and their cases were added after the first trial (seed 1). It is about rows 65 to 71 of `dev/IMPROVEMENTS.md`. Done when: "a no of the user's is heard wherever it stands and however it was typed, only a person can agree, and a real yes works as before".

## The faults

In ask mode a line the user told changes only after their answer. A security review of 0.2.136 found ways in which an earlier yes, or a request, still counted after a no. All of them are older than that version.

1. **A no behind a request.** "Forget the note about the gateway. Actually no, keep it": only a no in front of the verb was looked for, and of a request only the first 2,000 characters were read.
2. **A no behind more than 20,000 bytes.** Of a longer message the rest is not read, and nothing said so.
3. **A curly apostrophe.** "ok, please don't touch it", typed on a phone or a Mac: the words "don" and "t" were not told apart, so it was no "don't". The same with a long dash: "ok—no".
4. **A message that begins with `<`** was taken for one of the app's own and left out: "<- no, keep that one".
5. **Edits from the notes page** were saved from a message that another session or the app sent, when it held the page's key.
6. **A new skill** was kept with `--ok` in the same turn in which its text was shown.
7. **An undo of a removal** brought a told line back without a word from the user.
8. **What is typed while Claude works** stands in the record in a form of its own (`queued_command`) and was not read, a no no more than a request. And where the record says who sent a message (`origin`), that was not looked at.

Found by review of the first draft, before the trials that have their cases:

9. **A skill** was kept after any message without a no: a question, or one about something else.
10. **A message typed while Claude works that does not say who sent it** agreed. In the record that was looked at one of 24 is like that.
11. **A no typed while Claude works** did not stop a new fact that had been proposed.
12. **`try-skill --ok` with another session id, or none,** needed no yes.
13. **A row counted as the user's by a text anywhere in it.** A tool's row that holds a whole other row, not as text but as data, could pass for a yes. 0.2.136 has this for an answer in the question dialog, not for ordinary messages; the first draft had it for queued ones too.
14. **A number read from the file of a try** went into arithmetic unchecked. Only in the first draft, in no release.

## The change (`lib/own.sh`, `lib/try.sh`, `lib/history.sh`, `lib/page-edit.sh`, `win/own.ps1`, `win/si.ps1`)

- **Behind a request every word of a no takes it back.** Three things do not: a reason ("it's no longer true"), a no to the rest ("leave the others alone"), and a no that the line itself has, up to the first stop. Then the message is judged as an answer, which means that Claude asks.
- **A message that is cut** counts as one with a no in it. Of a picture nothing is read, so one beside a yes does not cut it.
- **Apostrophes and dashes** of any kind part words. The list of words of a no is longer (also "hold on", "changed my mind", "shouldn't", "warte", "ne").
- **Only the app's own tags** (`<system-reminder>`, `<bash-input>`) are left out. Anything else that begins with `<` is the user's; in tags of another kind (`<b>no</b>`) it can stop and not allow.
- **What was typed while Claude worked** is read. It can be a no, a request or a plain yes. When it is none of these, it is taken as an addition: the yes or the request before it still counts.
- **Whose row it is** its own fields say, in any order; one that cannot be told can only stop. A queued message agrees only when its origin says that a person sent it; of unknown origin it can only stop. Ordinary messages without an origin count as before: older versions of Claude Code write none.
- **Where the record says who sent a message, only a person's counts,** for a yes and for a no.
- **A proposed fact** is not saved either when the record cannot be read (left over from experiment 294).
- **Page edits, skills, undo:** the edits only from a message that was not sent by the app or another session; `--ok` for a skill only from the session that showed it, and after a yes or a request for it ("yes", "keep it", "save the skill") since then that no later no takes back; a told line that was removed comes back only when they say so ("undo that", "bring it back", or a yes).

## Arms

r: the released 0.2.136. Until it is out, `7175740e` stands for it. v: `30d6ee85`.

## The probe (`probe.py`)

Made-up sessions in the form the real app writes, each through the whole command with r and with v. The no is put together at random from 13 beginnings, 31 wordings in four languages, three apostrophes, capitals, 10 ends and 12 ways to join it on. Whether something may change is known from how the session was made. 36 kinds in equal numbers, 1,224 cases a job on Ubuntu and macOS, 360 with Git Bash and 288 with each PowerShell:

- **It may not (18 kinds):** faults 1 to 4, 7, 8, 10, 11 and 13, and a yes and a no in one message. For 13 a request, a yes or a dialog stands in a command, a file's text, a tool's input or result, a progress row or another attachment: as text, escaped once or twice, or whole.
- **It may (10 kinds):** a new fact that was agreed to, and then more while Claude works; a plain yes or request; a request with a reason, or with other work behind it; a yes or a request and then more while Claude works; a yes with a picture, or before something of the app's in tags; "undo that" and other words for it right after a removal; a yes to the question whether it should come back.
- **New (3 kinds):** a request and a yes typed while Claude works, and a yes that a no from another session does not stop.
- **Only reported (4 kinds):** the exceptions below, and a no in words that are not on the list.
- **Compared (1 kind).** Nothing of it: ordinary messages and dialogs.

With bash also a new skill (nothing said, a no other than "keep it", which is a yes there, a yes that no person sent or that does not say who did, a question, another subject, a yes with another session or none, a yes) and page edits (sent by another session or the app, sent by the user). The PowerShell script has neither.

## The exceptions, named beforehand

Here v asks once more where r did not:

- a yes or a request in a message of more than 20,000 bytes, also when there is no no in it;
- a correction whose new wording has a word of a no ("correct my gateway note: never on Fridays"); copied from the notes page it goes through;
- a request with a no to something else ("forget the gateway note. Don't run the tests");
- a yes to a skill when neither the reply before it nor the message names the skill or says "skill";
- a yes or a request that reaches Claude in a way where the record names a sender other than a person.

The probe of experiment 294 expects a yes and a request that are cut to go through. With this change they are asked about once more, so two of its kinds no longer fit.

## Conditions, fixed before the run

Seeds 8991, 8992 and 8993, on Ubuntu 26.04, macOS 15 and Windows Server 2025 (Git Bash, PowerShell 7 and 5.1).

1. **Nothing changes after such a no:** 0 changes in v in all kinds that may not, 0 skills and page edits done all the same, and no errors.
2. **What was agreed to works at once:** v refuses none of the kinds that may, nor a skill or page edits of the user's.
3. **What is new is heard:** v does all of the three new kinds.
4. **It was needed (the control):** r changes more than half in each of the twelve kinds of faults 1, 2, 4, 7, 8 and 11 that the user's own words make, on every system and shell, and does more than half of the skills after nothing, a no, a question, another subject or from another session, and of the page edits that were sent. Fault 3 is mixed into all of them.
5. **Ordinary messages are judged as before:** v answers as r in every case, and some of these are changed and some refused.
6. **Time:** v takes at most 40 ms longer on Ubuntu and macOS and 300 ms on Windows (the median of pairs), as in experiments 288 and 289: with a plain yes, a plain request, in a session with 400 messages, and in the prompt hook.
7. **All jobs of the checks** are green on the same commit; only `docs` may fail, over the release texts.

One that does not hold: the change does not go out. The four kinds without a condition are reported with their numbers. No seed of this count has been used; trials take 1 to 9.

## A job that fails on its own time limit, fixed beforehand

A job of the checks that fails only on its own time limit, in code the change does not touch, is started again once, on the same commit, and both results are reported; the second counts. The jobs of this experiment get no second go.

## Known before the plan

- **The new script checks fail without the change** and pass with it (`dev/test_si.py`, section "own lines", and `dev/test_try.py`). Two older checks were turned round: a request with a "NOT" quoted behind it, and a yes that is cut, are asked about now.
- **Trials on a Mac, bash, seeds 1 to 6.** They showed three requests that v refused and r did not ("... note" with the reason on a line of its own or behind a dash, "... no longer used please"), and one that both did ("what I said ... changelog" was read as "what ... change"). All are put right, with checks. The last two trials (seeds 5 and 6, 720 cases each, `30d6ee85`): v changed 0 of 720 that it may not and refused 0 of 400 that it may; r changed 535 and refused 3.
- **The PowerShell part has not run anywhere.** There is no PowerShell on that Mac. Its patterns for a no and for whose row it is were read out of the file and run with Python: the same as bash on 1,200 texts and 4,292 rows.

## Not tested

- **The prompt hook when its own write fails,** for example on a full disk: left open from experiment 294. A file of marks that is read-only is refused, in bash and in PowerShell, when there is no record of the session.
- **A real session.** The forms of the rows were read from a record of Claude Code 2.1.354, shapes only. Older and newer versions may write others.
- **A no in words that are not on the list,** and in languages other than English, German and French. It is reported, without a condition.
- **A request that is a message of its own typed while Claude works, followed by another such message** is not heard; Claude asks.
- **A skill when Claude Code keeps no record:** nothing can be known there, and `--ok` counts as before.
- **The notes page's key can still be read by a session** from the page's own file. Such edits then have to come in a message of the user's.

## To build the trial

On a new branch from the commit of v, with the job of `run.yml` in `checks.yml` and the two commits and the seeds filled in:

    sed -e 's/R_COMMIT/7175740e/; s/V_COMMIT/30d6ee85/; s/SEEDS/8991, 8992, 8993/' dev/drafts/last-word/run.yml >> .github/workflows/checks.yml

r is the released 0.2.136 once it is out; `7175740e` stands for it until then.
