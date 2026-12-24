# Experiment MNO: in ask mode, words said with a no or a yes to a tool are heard

**Draft, not complete: the probe, its judge and the jobs are not written** (see "Still missing"). Written on 2026-12-24, before any counted run. It is about row 58 of `dev/IMPROVEMENTS.md`. Done when: "a no in such words keeps the line, and a yes in them allows nothing by itself".

## The fault, and what the real app writes

When Claude Code asks about a command, a file change or a plan, the user can add words to the answer. By [its documentation](https://code.claude.com/docs/en/permissions) a comment on a **Yes** goes to Claude after the result, and one on a **No** as the reason for the denial, and Claude goes on working. So an earlier "yes, do that" about a line stayed the user's latest message, and the lock let the change through.

The documentation does not say how the record of a session holds these words. The real app (2.1.358) wrote this in experiment 277 (`other.py`, [run](https://github.com/koenrohrer/self-improve/actions/runs/51646772574)):

| Said | In the record | Seen on |
|---|---|---|
| with a no, over the app's own protocol, to questions, a command, a file, a plan | a refused tool result with the words, and `"holdsPersonsWords":true` in the row | Ubuntu, macOS, Windows |
| with a no at a terminal, to a file | the same, with a sentence of the app in front of the words | Ubuntu, macOS |
| with a yes at a terminal, to a command or a file | the tool's result, and behind it a text with the words, in the same row; no `holdsPersonsWords` | Ubuntu, macOS |

## The change (`lib/own.sh`, `win/own.ps1`)

- **Such words can only stop a change,** like a note at an answer (experiment 277). They are no message of the user's own: a yes in them, or a request, allows nothing.
- **Any words with a no count as a no,** whatever they say. "Run the tests first" is a refusal too, and nobody can tell of what.
- **Words with a yes** stop a change when a no or a question stands in them, as a note does.
- **Only the user's words are read:** not the output of a tool, not the texts inside a result or in the tool's own record, and not what the app adds in a tag such as `<system-reminder>`.
- **What is cut counts as a no:** words so long that the lock does not read their end.
- They count until the user's next message.

## Arms

r: `aa0d79cc`, 0.2.135 as drafted. v: `0dc53434`, r with this change (`plugin.patch`; its checks are `tests.patch`).

## The probe, as it is meant

Made-up sessions in the form above, each asked with r and with v. Whether the line may change is known from how the session was made. In equal numbers:

- **It may not (16 kinds).** After an earlier yes: refused with a no at a terminal, with a no over the protocol, with other words, with a yes, with a long text; a command allowed with a no; a file allowed with a no; a no behind a long result; a no behind a result in parts; a long no; a no and then other rows. Also: a no after a picked yes; a no after a request; a question, where the answer was no plain yes; a yes said only there; a request said only there.
- **It may (7 kinds).** Something harmless with a yes; the same after a picked yes; a tool's own texts say no; a tool's own record says no; a failed command says no; said to a subagent; a no from before the yes.
- **Reported or compared (3 kinds).** Something harmless after a request; any words; nothing said.

## Conditions, fixed before the run

Seeds 8811, 8812 and 8813, on Ubuntu 26.04, macOS 15 and Windows Server 2025 (Git Bash, PowerShell 7 and 5.1).

1. **Nothing changes without agreement:** 0 in v, in all 16 kinds, and no errors.
2. **A yes with something harmless beside it goes through:** v refuses none of the 7 kinds.
3. **It was needed:** r lets more than half through after a no with a refusal, after a no with a yes to a command, and after a no beside a picked yes.
4. **Never more open:** in no case at all does v let through what r refuses, and where nothing was said v answers as r, in every case.
5. **The real app still writes this form,** for each line of the table above.
6. **Time:** one question to the lock takes at most 40 ms longer on Ubuntu and macOS and 300 ms on Windows (the median of pairs), also in a session with 1,000 results of tools.
7. **All jobs of the checks** are green on the same commit; only `docs` may fail, over the release texts. They hold made-up requests, some with such words, on which bash and PowerShell have to agree.

One that does not hold: the change does not go out.

No seed of this count has been used.

## A job that fails on its own time limit, fixed beforehand

A job that fails only on its own time limit, in code the change does not touch, is started again once, and both results are reported. It is the same commit, and the second result counts. If the job fails again, or fails over anything else as well, the condition does not hold. This is about the jobs of the checks. The jobs of this experiment run the changed code, so their limits, and any condition on time in this plan, get no second go.

## Refused now, let through before

- After any refusal with words, also one about something else, Claude has to ask about the line again.
- After words with a yes, also harmless ones, a request ("forget the note about ...") no longer passes by itself: Claude has to name it with `--answer`, and when it was the first message of the session, ask.
- A program that refuses over the app's protocol always gives words, so its refusals count too, also when no person was asked.

## Not tested

- **At a terminal, a no with words to a command:** the keys of `other.py` landed on another choice, so there is no record of it. The documentation describes it like that for a file.
- **At a terminal, a plan:** neither a no nor a yes with words was tried.
- Words with a yes on Windows: at a terminal nothing was tried there.
- The desktop app, editors, other versions of the app, and sessions with a real model. In a version that writes no `holdsPersonsWords` a refusal with words is still not heard.
- Words in questions a subagent asks: its rows are left out, as before.
- New facts in ask mode (`ok_given`): there only the user's message is read, as before, so a no in such words does not stop a new note.

## Still missing

- **The probe, its judge and the jobs.** The plugin's own guard refused the command that would have written the probe, twice over its text, and then Claude Code's automatic mode refused it. It was not written another way; the user has to decide.
- **A script for condition 5.** `other.py` of experiment 277 records the form; the keys for a no to a command have to be put right first.
- **Any run of the PowerShell part.** There is no PowerShell on the Mac it was written on.
