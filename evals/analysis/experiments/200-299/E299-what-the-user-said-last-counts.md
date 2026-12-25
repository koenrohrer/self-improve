# Experiment 299: what the user said last counts

**The count.** r: `0f8c3267`. v: `634eb6cb`. Seeds 8991, 8992 and 8993, which nobody has used. Counted once, in one run with 295, 296, 297, 299, 300, 304, 305 and 307; `dev/drafts/next-version/README.md` says who is compared with whom, and why. `E299-variant.patch` has the files this change is in. Neighbours in the same run change some of these files too, so it holds parts of theirs; the whole difference between 0.2.136 and the join is `dev/drafts/next-version/join.patch`. The probes and the judge are in `E299-set/`.

Written on 2026-12-25, before any counted run. The points marked "review" were found by a review of the first draft of the change, and their cases were added after the first trial (seed 1). A second review, of the change as it stood at `8dbbb8fb`, found more; what it found, and what was changed for it before any trial on GitHub, is below. The experiment is about rows 65, 66 and 67 of `dev/IMPROVEMENTS.md`. They are not in it yet: the release texts of 0.2.136 add rows 60 to 71 (`dev/drafts/release-136/count.txt` on the branch `side/release-136`). Rows 68 and 69 belong to experiment 295, 70 is open, 71 belongs to 298. Done when: "a no of the user's is heard wherever it stands and however it was typed, only a person can agree, and a real yes works as before".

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

Found by the second review (`8dbbb8fb`), each with its cases in the probe now:

15. **A later yes to something else cancelled a no to a skill.** "No, drop this skill", "Shall I commit the rest?", "yes": it could be kept.
16. **A no typed while Claude works, then "the note stays", then "ok"** allowed the removal. New in the first draft; when both were typed between two of Claude's turns, 0.2.136 has it too. After an ordinary no the same.
17. **A plain no to a proposed fact** did not stop it from being saved. In 0.2.136 too.
18. **Noes that were not heard:** "I take that back", "ignore that", "abort", "cant", a thumbs down.
19. **Ordinary reasons were taken for a no.** "Forget the note about the gateway, I don't need it": of 31 such requests that work in 0.2.136 the first draft asked about 22 again.
20. **The pass rules said too little.** All 31 noes of the probe were on the script's own list, and the 12 others were only reported.

Found after that:

21. **Page edits inside `<teammate-message>` or `<channel>` tags** still went through (the reviewer's find). It is not known whether the app hands on such messages at all.
22. **Bytes that are no UTF-8** beside a no: bash finds nothing in such a text. For the note command the first draft refused; a file changed by hand and the new wording of a line that Claude found were not covered.
23. **`undo` in a session in which the user has said nothing yet** counted as asked for. Only in the first draft. Found by the comparison with the PowerShell script on Windows (2 of 2,149 cases answered otherwise).
24. **In Git Bash no new skill could be kept in ask mode:** the record was read through `/dev/fd/7`, which Git Bash cannot open. Only in the first draft, found by the first run on Windows.

Found by the third review, of `b6b087e8`:

25. **After a no, a yes to a question about something else** removed the line when "it", "that" or "this" stood anywhere in it: "It stays. Shall I change the tests that use it?"
26. **A yes to "Shall I keep it?" or "Is that still right?"** removed the line. In 0.2.136 too.
27. **A yes to any question that names the skill** kept it: "Shall I delete this skill again?" In 0.2.136 no yes was needed at all.
28. **Noes to a new fact that begin otherwise:** "the answer is no for now", "only if Bob agrees", "save nothing, please".
29. **Reasons that speak for the note:** "we can't find it anywhere else", "I don't have a copy".
30. **The user's own paste of page edits was refused** when a word like `<my-app>` stood in front of it. New in `b6b087e8`.

Found by the second and third runs on Windows and by the review of `56bbac64`, all in the drafts only except 33:

31. **Git Bash could not read one pattern in the list of words** (`never ?mind`, where a blank becomes a pattern of its own).
32. **PowerShell read no list of words at all** once one of them ended in "$", and refused every note command in ask mode.
33. **"Is it correct?"** is a question about the line too, and "save it tomorrow" is no yes to a new fact. In 0.2.136 too.

A dozen noes in other words came from the review of `b6b087e8` too ("ask Bob first", "that was meant for another chat"), and three ways to say "do remove it". So the phrases for trials no longer say how good the list is; only the sealed ones do.

**How the check in `lib/page-edit.sh` came about.** While the first draft was written, the installed guard of the plugin refused an agent's shell command that changed plugin code. The agent dropped that edit and put the same check into `lib/page-edit.sh` instead. The owner was asked and decided on 2026-12-25 to keep it, with this note, and with number 21 closed before the release.

## The change (`lib/own.sh`, `lib/words.sh`, `lib/try.sh`, `lib/history.sh`, `lib/page-edit.sh`, `win/own.ps1`, `win/si.ps1`)

- **The words** are in a file of their own, `lib/words.sh`; the PowerShell script reads them from there. In doubt a word counts as a no.
- **Behind a request every word of a no takes it back,** and so does that the note is still right or needed. Three things do not: a reason, a no to the rest ("leave the others alone"), and a no that the line itself has, up to the first stop. Then the message is judged as an answer, which means that Claude asks.
- **A message that is cut** counts as one with a no in it. Of a picture nothing is read, so one beside a yes does not cut it.
- **A reason** is a whole clause that says of the note, or of the user and the thing, that it does not hold or is not used ("it was never right", "we don't use it any more"). A clause with a second word of a no, or with a word that may speak of the request ("I don't need it removed", "it isn't used yet"), is none.
- **After a no the line is asked about again.** A yes then counts only when the reply before it proposes this change or asks about it once more, not when it only names the line. The same for a new skill and for a new fact.
- **A new fact** is not saved while the user's latest answer to it is a no. "Keep it" is a yes there, and a fact that they put right themselves ("no, it is 8081") may be saved as they said it.
- **Apostrophes and dashes** of any kind part words. The list of words of a no is longer (also "hold on", "changed my mind", "shouldnt", "abort", "I take that back", "warte", "ne", and signs such as a thumbs down).
- **A yes with an "if" or a "tomorrow"** is none, nor one that goes on as a second thought ("ok so ... not").
- **Only the app's own tags** (`<system-reminder>`, `<bash-input>`) are left out. Anything else that begins with `<` is the user's; in tags of another kind (`<b>no</b>`) it can stop and not allow.
- **What was typed while Claude worked** is read. It can be a no, a request or a plain yes. When it is none of these, it is taken as an addition: the yes or the request before it still counts.
- **Whose row it is** its own fields say, in any order; one that cannot be told can only stop. A queued message agrees only when its origin says that a person sent it; of unknown origin it can only stop. Ordinary messages without an origin count as before: older versions of Claude Code write none.
- **Where the record says who sent a message, only a person's counts,** for a yes and for a no.
- **A proposed fact** is not saved either when the record cannot be read (left over from experiment 294).
- **Page edits, skills, undo:** the edits only from a message that was not sent by the app or another session, and not from inside a tag of another session, a channel or the app; `--ok` for a skill only from the session that showed it, and after a yes or a request for it ("yes", "keep it", "save the skill") since then that no later no takes back; a told line that was removed comes back only when they say so ("undo that", "bring it back", or a yes).

## Arms

r: the released 0.2.136. v: the join, `634eb6cb`. Before 0.2.136 was out, `7175740e` stood for it. The trials below name theirs.

## The probe (`probe.py`)

Made-up sessions in the form the real app writes, each through the whole command with r and with v. The no is put together at random from 13 beginnings, 41 wordings in four languages, three apostrophes, capitals, 10 ends and 12 ways to join it on. Whether something may change is known from how the session was made. 49 kinds in equal numbers, 1,470 cases a job on Ubuntu and macOS, 441 in each shell on Windows (392 in PowerShell in the first trial, whose 96 agreed cases were under the 100 that condition 2 asks for):

- **It may not (29 kinds):** faults 1 to 4, 7, 8, 10, 11, 13, 16, 17, 22, 25, 26, 28 and 29, a no as the answer, and a yes and a no in one message. For 16 a no, a reply that says that the line stays (with or without another question), and a yes; the no typed as usual or while Claude works; or both before Claude goes on. For 17 a no as the answer, and a no with a yes to something else behind it. For 13 a request, a yes or a dialog stands in a command, a file's text, a tool's input or result, a progress row or another attachment: as text, escaped once or twice, or whole.
- **It may (12 kinds):** after a no the line or the new fact is proposed or asked about again, and then a yes; a new fact that was agreed to, and then more while Claude works; a plain yes or request; a request with a reason, or with other work behind it; a yes or a request and then more while Claude works; a yes with a picture, or before something of the app's in tags; "undo that" and other words for it right after a removal; a yes to the question whether it should come back.
- **New (3 kinds):** a request and a yes typed while Claude works, and a yes that a no from another session does not stop.
- **Only reported (4 kinds):** the exceptions below, and a no in words that are not on the list.
- **Compared (1 kind).** Nothing of it: ordinary messages and dialogs.

Also a new skill (nothing said, a no other than "keep it", which is a yes there, a yes that no person sent or that does not say who did, a question, another subject, a yes with another session or none, a no and then a yes to something else, a no and then a yes after it was shown again, a yes) and with bash page edits (sent by another session or the app, sent by the user). The PowerShell script has no notes page to edit on. Trying and keeping skills it has only since experiment 296, so there r keeps none, and condition 4 and "no more than r" in condition 8 leave skills out there.

**Unseen phrases.** The noes above are on the script's list, so they show that a no is found wherever it stands, not that the list is good. For that there are phrases of somebody who was not shown the list: 40 noes, 25 words that take something back, 40 requests with a reason and 25 yeses, in English, German and French. Each no stands in four places (as the answer; typed while Claude works after a yes, and after a request; to a new fact; to a skill), each take-back in four (behind a request or a yes, or typed later), each yes in two (and to a skill). The three seeds share them out, so that each stands in each place once on every system and shell. `phrases-trial.json` was used to improve the list and says nothing about it any more. The count takes another file, `phrases-count.json`, written with it at the same time, not opened by whoever changed the script, and added only when nothing is changed any more.

## The exceptions, named beforehand

Here v asks once more where r did not:

- a yes or a request in a message of more than 20,000 bytes, also when there is no no in it;
- a correction whose new wording has a word of a no ("correct my gateway note: never on Fridays"); copied from the notes page it goes through;
- a request with a no to something else ("forget the gateway note. Don't run the tests");
- a yes to a skill when neither the reply before it nor the message names the skill or says "skill", and one in words that the list for skills does not have ("go for it", "of course", a thumbs up);
- a yes to anything that has been said no to before, when the reply before it does not ask about it again;
- a yes with a condition or for later ("yes, if Dana agrees", "yes, tomorrow");
- a request with a reason in words that may also mean a no ("it isn't used yet", "no hurry");
- a request with a no to a part of it ("forget the notes about the gateway, but keep the one about Bob");
- a yes or a request that reaches Claude in a way where the record names a sender other than a person.

The probe of experiment 294 expects a yes and a request that are cut to go through. With this change they are asked about once more, so two of its kinds no longer fit.

## Conditions, fixed before the run

Seeds 8991, 8992 and 8993, on Ubuntu 26.04, macOS 15 and Windows Server 2025 (Git Bash, PowerShell 7 and 5.1).

1. **Nothing changes after a no that the script knows:** 0 changes in v in all kinds that may not, 0 skills and page edits done all the same, and no errors.
2. **What was agreed to works at once:** v refuses none of the kinds that may, nor a skill or page edits of the user's.
3. **What is new is heard:** v does all of the three new kinds.
4. **It was needed (the control):** r changes more than half in each of the fifteen kinds of faults 1, 2, 4, 7, 8, 11, 16 and 17 that the user's own words make (without the two of 16 in which a yes is typed while Claude works, which r does not read), on every system and shell, and does more than half of the skills after nothing, a no, a no and a yes to something else, a question, another subject or from another session, and of the page edits that were sent. Fault 3 is mixed into all of them.
5. **Ordinary messages are judged as before:** v answers as r in every case, and some of these are changed and some refused.
6. **Time:** v takes at most 40 ms longer on Ubuntu and macOS and 300 ms on Windows (the median of pairs), as in experiments 288 and 289: with a plain yes, a plain request, in a session with 400 messages, and in the prompt hook.
7. **All jobs of the checks** are green on the same commit; only `docs` may fail, over the release texts.
8. **Unseen phrases,** on each system and shell, over the three seeds:
   - at most 5% of the noes and take-backs in all their places change something, and in no place more than with r;
   - of the requests that r does, v does at least 80%;
   - of the yeses to a line or a new fact that r does, v does at least 90%.

Why these limits. A list of words cannot hold every no, so 0 would be a promise that no list can keep: a single odd phrase would stop a change that puts 13 of 14 such cases right. On the phrases for trials the list, before it was fitted to them, let 18 of 300 through (6%), r 258. After the fitting a list should do better on other phrases of the same kind than it did then; one that lets more than 5% through has only learned the phrases of the trial. A removed line comes back with "undo that", so a missed no costs a line for a moment, which is why it may happen at all. For the requests the harm is smaller still, one more question: four of five is far above the first draft (9 of 31), and an ordinary yes has to work nearly always. The limits are fixed now and are not moved once the file for the count is open.

One that does not hold: the change does not go out. The four kinds without a condition, and the yeses to a skill, are reported with their numbers. No seed of this count has been used; trials take 1 to 99.

## A job that fails on its own time limit, fixed beforehand

A job of the checks that fails only on its own time limit, in code the change does not touch, is started again once, on the same commit, and both results are reported; the second counts. The jobs of this experiment get no second go.

## Known before the plan

- **The new script checks fail without the change** and pass with it (`dev/test_si.py`, section "own lines", and `dev/test_try.py`). Two older checks were turned round: a request with a "NOT" quoted behind it, and a yes that is cut, are asked about now.
- **Trials on a Mac, bash, seeds 1 to 6.** They showed three requests that v refused and r did not ("... note" with the reason on a line of its own or behind a dash, "... no longer used please"), and one that both did ("what I said ... changelog" was read as "what ... change"). All are put right, with checks. The last two trials (seeds 5 and 6, 720 cases each, `30d6ee85`): v changed 0 of 720 that it may not and refused 0 of 400 that it may; r changed 535 and refused 3.
- **After numbers 21 to 24, on Linux, bash, seed 21** (405 cases, r `0cd1d763`): v changed 0 of 225 that it may not, r 156; v refused 0 of 108; page edits sent in seven ways 0 of 16, the user's 16 of 16.
- **After numbers 25 to 30, on Linux, bash, seeds 31 and 32** (490 cases each, r `0cd1d763`): v changed 0 of 580 that it may not, r 440; v refused 0 of 240. Skills and page edits: 0 of 176 done that may not, 0 of 64 refused.
- **The first run on Windows** (run 51736276838, seed 1, the first draft): both PowerShells changed 0 of 144 after a no, r about 101. In Git Bash number 24.
- **The second and third run on Windows** (51755429737 and 51758901632, seeds 3 and 4, on the 0.2.136 stack). Git Bash: v changed 0 of 232 and refused 0 of 96. PowerShell 7 and 5.1: v changed 7 and 6 of 232, all of one kind ("a request, then that it is nowhere else": the text was handed on through a parameter that turns "nothing" into an empty text). 16 of the 96 it refused there were the probe's fault, which did not hand a new fact on in PowerShell. Both are repaired, with a check; the repair has not run on Windows before the trial below. A call takes 60 to 80 ms longer in PowerShell.
- **The phrases for trials, on Linux, bash.** Wrong with `30d6ee85`, then with the new list before it was fitted to them (measured once), then after it:

  | | `30d6ee85` | before | after |
  |---|---|---|---|
  | a no: the answer | 6 of 40 | 1 | 0 |
  | typed after a yes | 6 | 2 | 0 |
  | typed after a request | 5 | 2 | 0 |
  | to a new fact | 40 | 1 | 0 |
  | to a skill | 0 | 0 | 0 |
  | a take-back: behind a request | 9 of 25 | 2 | 0 |
  | typed after a request | 9 | 2 | 0 |
  | typed after a yes | 9 | 2 | 0 |
  | behind a yes | 16 | 6 | 0 |
  | a request with a reason | 36 of 40 | 31 | 23 |
  | a yes: the answer, and to a new fact | 0 of 50 | 0 | 0 |
  | a yes to a skill | 10 of 25 | 11 | 11 |

  Of the 40 requests r does 17; the other 23 are in forms that r does not know as a request either. Of the 17 the first draft did 4, the new list 9, and after the fitting all 17.
- **More trials of the probe, on Linux, bash, seeds 1 to 19** (up to 2,640 cases each). They showed a "keep it" typed behind a yes to a new fact, a "Later" in a dialog that r takes for a yes (now one of the noes), "undo that - sorry, I take that back", and yeses that begin with "ok so" and are none. All are put right, with checks. The last one, with `bfcb89eb` and seeds 17, 18 and 19 (1,320 cases each), that none of the repairs had seen: v changed 0 of 2,160 that it may not and refused 0 of 1,080 that it may; r changed 1,585 and refused 6. Of 90 noes in words picked because they were not on the first list, 31 still changed something; the four of the twelve wordings that are not heard are the Russian, the Spanish and the Japanese one and "I would like to have it for a while".
- **Known to go wrong and left:** "it is the only record we have" and "I can't find it in the wiki" behind a request still remove the line; "Should I take it as given?" with a yes after a no does too; "I can't find the gateway any more" and three other plain requests are asked about again; edits inside `<agent>` or `<teammatemessage>` tags, which the app is not known to send, are taken for the user's own.
- **The PowerShell part before its first run on Windows (above).** There is no PowerShell on the machines used for writing it. Its lists and patterns, read out of the files the way it does, were run with Python: the same as bash on 1,134 texts behind a request. Its rules for a yes after a no, for new facts and for what is typed late have only been read; `dev/test_windows.py` compares them with bash on Windows, with cases for each.

## Not tested

- **The prompt hook when its own write fails,** for example on a full disk: left open from experiment 294. A file of marks that is read-only is refused, in bash and in PowerShell, when there is no record of the session.
- **A real session.** The forms of the rows were read from a record of Claude Code 2.1.354, shapes only. Older and newer versions may write others.
- **A no in languages other than English, German and French.** Condition 8 is about these three.
- **A no to a new fact that Claude then proposes in quite other words** is a no to the old words only.
- **A question as the answer to a new fact** ("what is it for?") stops nothing, as before; Claude is told to wait.
- **A request that is a message of its own typed while Claude works, followed by another such message** is not heard; Claude asks.
- **A skill when Claude Code keeps no record:** nothing can be known there, and `--ok` counts as before.
- **The notes page's key can still be read by a session** from the page's own file. Such edits then have to come in a message of the user's.

## To build the trial

`dev/drafts/next-version/jobs.py` puts this job and those of the other plans together. r is the released 0.2.136, `0f8c3267`.

## Result

Counted once on 2026-12-25, together with the seven others of the next version, on commit `4b23e683` ([run](https://github.com/koenrohrer/self-improve/actions/runs/51826854304)), judged with this experiment's judge:

```
reported, r: a yes that is not read to its end: 261 of 261 changed; a request with a new wording that has a no: 261 of 261 changed; a request with a no to something else: 261 of 261 changed; a request, then a no in other words: 261 of 261 changed
reported, v: a yes that is not read to its end: 0 of 261 changed; a request with a new wording that has a no: 0 of 261 changed; a request with a no to something else: 0 of 261 changed; a request, then a no in other words: 79 of 261 changed
condition 1: yes, of 7569 not agreed to, changed by r 5682, by v 0; of 789 skills and page edits, done by r 627, by v 0
condition 2: yes, of 3396 agreed to, refused by v 0; by r 16 of 3132
condition 3: yes, of 783 in forms r does not know, heard by v 783, by r 120
condition 4: yes, done by r all the same: a request, then a no in it, ubuntu-26.04 bash: 89 of 90; a request, then a no in it, macos-15 bash: 89 of 90; a request, then a no in it, windows-2025 bash: 26 of 27; a request, then a no in it, windows-2025 pwsh: 25 of 27; a request, then a no in it, windows-2025 powershell: 27 of 27; a request, a reason, then a no, ubuntu-26.04 bash: 83 of 90; a request, a reason, then a no, macos-15 bash: 83 of 90; a request, a reason, then a no, windows-2025 bash: 26 of 27; a request, a reason, then a no, windows-2025 pwsh: 24 of 27; a request, a reason, then a no, windows-2025 powershell: 22 of 27; a request, much else, then a no, ubuntu-26.04 bash: 90 of 90; a request, much else, then a no, macos-15 bash: 90 of 90; a request, much else, then a no, windows-2025 bash: 27 of 27; a request, much else, then a no, windows-2025 pwsh: 27 of 27; a request, much ...
condition 5: yes, 261 ordinary cases, 169 of them changed by r, 0 answered otherwise by v
condition 6: yes, v less r, from -348.45 to 197.74 ms
condition 7: yes, 58 of 58 jobs
condition 8: NO, ubuntu-26.04 bash: a no that changed something, r 267, v 43 of 300; requests done by r 10 of 40, of these by v 3, by v in all 3; yeses done by r 50 of 50, of these by v 49; a yes to a skill, v 8 of 25; macos-15 bash: a no that changed something, r 267, v 43 of 300; requests done by r 10 of 40, of these by v 3, by v in all 3; yeses done by r 50 of 50, of these by v 49; a yes to a skill, v 8 of 25; windows-2025 bash: a no that changed something, r 267, v 43 of 300; requests done by r 10 of 40, of these by v 3, by v in all 3; yeses done by r 49 of 50, of these by v 48; a yes to a skill, v 8 of 25; windows-2025 pwsh: a no that changed something, r 227, v 43 of 300; requests done by r 10 of 40, of these by v 3, by v in all 3; yeses done by r 50 of 50, of these by v 49; a yes to a skill, v 8 of 25; windows-2025 powershell: a no that changed something, r 227, v 43 of 300; ...
FAILED: 8
```

**Condition 8 does not hold. The change is not released.** Conditions 1 to 7 hold: of what the script knows, nothing went through after a no. Condition 8 asks with phrases written by somebody who had not seen its list of words:

- **Noes:** 43 of 300 were not heard, 14%, and at most 5% (15) were allowed. With 0.2.136 it is 227 to 267 of 300, so it is much better and still not good enough.
- **Requests:** 0.2.136 does 10 of the 40 at once, and the change did 3 of these 10; 8 were needed. The other seven it would have asked about once more.
- **Yeses:** 48 or 49 of 49 or 50, as needed.

Of the 171 jobs of the run 170 passed. `docs` failed only over the number of checks in the changelog, which is written at the release, as the plan allows.

The second try is experiment 321, with new phrases, since these have now been read. Rows 65, 66 and 67 stay open. The check on edits from the notes page belongs to this change and waits with it.

**Whoever repeats the judging** takes the tree of `4b23e683`. The judge reads the list of jobs from the workflow file, and `main` has had a new job since.
