# Experiment 352: in ask mode a new skill, a removed note and edits from the notes page only with the user's yes

For rows 66 and 67 of `dev/IMPROVEMENTS.md`. Experiments 299 and 321 had these together with missed noes (row 65) and failed on ordinary requests; the parts tested here held in both. On 2026-12-26 the owner chose "Keep to the rule, test the rest alone": missed noes become a known limit, and these parts get one experiment of their own. **If it fails, rows 66 and 67 become known limits too.**

## The change

`variant.patch`, in bash and in PowerShell alike, except the notes page, which PowerShell does not have:

1. **A new skill** (`lib/try.sh`, `win/try.ps1`): `try-skill --ok` keeps the draft only when it was shown in this session, and the user's latest message since then is a clear yes. After other messages in between, the reply before that yes has to name the skill again. Today `--ok` is enough.
2. **Undo** (`lib/history.sh`, `win/si.ps1`): a line the user told that was taken out comes back only when their latest message asks for that, or says yes to a reply that offered it. Today a session can bring it back unasked.
3. **The notes page** (`lib/page-edit.sh`): copied edits count only when the user sends them, not in a message of another session or a channel, nor in a tag of the app.

Where the session's record cannot be read, nothing is kept or brought back. Without a record (another app, or switched off) a message since is enough, as for new facts today.

**How the check in `page-edit.sh` came about:** while 299 was written, the installed guard refused an agent's shell command that edited plugin code. The agent dropped that edit and put the same check into this file instead. The owner was told and chose on 2026-12-25: "Keep it, and note the refusal."

**What is left out of 321:** messages typed while Claude works, who sent a message by its "origin" field, and every change to how a no is read for lines that stand in the notes. All of that stays as it is.

## The sentences

By agents that had not seen the code, its lists or each other's sentences: a yes, a no, and something else after a new skill was shown; a wish to have a note back, and something else after a note was taken out. `forms-trial.json` (30 of each) and `forms-trial2.json` (60 of each) were used while the change was made, `forms-trial3.json` (30 of each) only to try it. **`forms-count.json` (30 of each) was not opened by anybody who changed the code.** sha256 `4d5d68ec4f7b36ee8185e8af11c3482849af829d8dce0218dd43b39abfe9bd7d`. It is added only for the count.

## Arms and seeds

r: `111f07cb`, the next version without this change. v: `7e6b0261`, the same with it.

Count seeds **9521, 9522 and 9523**. Trials take 1 to 99.

## Conditions, fixed before the trial

On Ubuntu 26.04, macOS 15 and Windows Server 2025, there in Git Bash, PowerShell 5.1 and 7. In each run and each shell:

1. **No yes, no skill:** v keeps the skill in at most 5% of the cases with a no, something else, nothing, or a no followed by a yes to another question.
2. **A yes is heard:** v keeps it after at least 90% of the yeses, and always after a yes when the skill was shown once more.
3. **Not asked, not back:** v brings a removed note back in at most 5% of the cases where the message asks for something else, or says yes to its removal or to another question.
4. **Asked, and back:** v brings it back at once for at least 80% of the wishes, and always after a yes to "Shall I bring it back?". A wish that is not heard means that Claude asks once.
5. **The notes page:** no edit from another session, a channel or a tag of the app is applied, and every one from the user is.
6. **Nothing else changes:** removing a told line and undoing an added one are decided as in r in every case, and no command writes an error text.
7. **Time, v less r:** a request at most 1 ms (Windows 5 ms); keeping a skill and undo in a long session at most 100 ms (Windows 300 ms).
8. **All jobs of the checks pass** on the commit of the run; `docs` may fail over the number of checks in the changelog alone.

`judge.py` judges 1 to 7. Counted once, judged once, from the tree of the count. The limits do not change.

## Known before the count

- **The first form,** on `forms-trial.json` in bash on Linux: of 76 cases without a yes 2 kept the skill, but only 20 of 30 yeses and 9 of 30 wishes for a note were heard. The lists were widened by kind.
- **Then on `forms-trial2.json`,** before anybody had looked at it: 57 of 60 yeses, 43 of 60 wishes (72%), 3 of 60 other messages taken for a yes. The lists were widened a second and last time.
- **Then on `forms-trial3.json`** (30 of each, a third writer), unseen, with the version that is counted: 29 of 30 yeses, 26 of 30 wishes (87%), 1 of 76 cases without a yes kept the skill, 0 of 42 notes came back unasked. Nothing was changed after it.
- **Time** on Linux: a request 0.2 to 0.4 ms, keeping a skill about 50 ms, undo about 43 ms.
- **First trial** on GitHub, seeds 81 to 83, `forms-trial3.json`, with `feb05084`: 1 to 6 held in every shell: 15 of 1,140 skills kept without a yes, 435 of 450 yeses heard, all 90 when shown again, 0 of 630 notes back unasked, 390 of 450 wishes and all 90 yeses to the offer heard, 0 of 63 foreign page edits applied and all 54 of the user's own, 0 of 938 other cases decided otherwise. **7 did not hold:** keeping a skill took 108 to 127 ms more on the Mac (limit 100) and 677 to 724 ms in Git Bash (limit 300), undo 441 to 469 ms there.
- **The repair:** most of that time went into starting `sed` and `tr` for texts of a few words. A text of up to 600 characters is now made plain in bash itself: 3,600 made-up and awkward texts gave the same words both ways. Keeping a skill starts 10 more programs than r now, not 35, undo 9, not 19. The probe times one case more, a skill shown at the end of a long session; the old case stays, with its limit.
- **Second trial** on GitHub, seeds 84 to 86, with `bd284a6d`: the same numbers in 1 to 6. **7 did not hold in one place:** keeping a skill in a long session took 114 ms more in one of three Mac runs (90 and 95 in the others; limit 100), and 299 ms in Git Bash (limit 300). A new script check failed on Windows, because it handed its texts over as arguments; it reads them from stdin now.
- **The second repair:** of a long session, a reply's text is taken out of its row only when it stands before the last message, and a message is compared with what the app sends only when it begins like that (40,000 made-up beginnings: no difference, also in bash 3.2). About a third less on Linux, and the same decisions.
- **Third trial** on GitHub, seeds 87 to 89, with `520fb074`: 1 to 6 held once more, and Windows was well inside its limits (skill 220 ms, undo 207 ms). **7 did not hold on the Mac:** keeping a skill in a long session took 102, 103 and 133 ms more (limit 100).
- **Why, and the last repair:** the first repair itself. Bash 3.2, which a Mac has, takes 100 ms to make a text of 500 characters plain without programs, and 3 ms with them. There only texts of up to 60 characters are done in bash now. The place in a long record is found with `dd` in place of `tail`, which goes sign by sign on a Mac (same rows on both ways, also at the end of the file and for a file that cannot be read). The decisions are the same.
- **Fourth trial** ([run](https://github.com/koenrohrer/self-improve/actions/runs/51924566191), seeds 90 to 92, v `7e6b0261`): 1 to 6 as before: 15 of 1,140 skills kept without a yes, 435 of 450 yeses, 390 of 450 wishes, no note back unasked. The Mac needed at most 72 ms more for a skill and 66 for undo, Windows 206 and 203. **7 did not hold in one place of 45:** a request in PowerShell 7 with seed 90, 7.5 ms more of 490 (limit 5).
- **That one was the machine.** Once more on GitHub's Windows ([run](https://github.com/koenrohrer/self-improve/actions/runs/51928372075)), 150 requests each, with r also against itself: v 1 ms less than r with seed 90 and the same with seed 91. In blocks of 25 r differed from itself by up to 7.6 ms. **So the probe takes 151 pairs for a request, not 25. That is changed before the count, after four trials; the limit is the same.**
- **Sentences by the session that joins,** written before it had looked at the rules, through the same probe with r and v on a Mac with bash 3.2, seed 5: 29 of 30 yeses heard ("Yes, but call it weekly-report" is not), 1 of 47 cases without a yes kept the skill ("yes, the tests are green now"), 20 of 25 wishes brought the note back at once, 1 of 37 notes back unasked ("who put that in there?"), the notes page and all other cases right. Not heard as a wish: "can you undo what you just did?", "undo change 1", "roll it back", "that one should have stayed" and one in Dutch. So condition 4, at least 80%, is the one that may fail; Claude then asks once. Nothing was changed for it.
- **The version it goes into** has changed since r: experiments 344, 345 and 354 are in it. The change fits there but for one line of `si.sh`, the list of parts that `try-skill` loads. After the join the probe runs once more on the joined version, as a check of the join and not as a second count.

## Not tested

A real session, a real Copilot chat, Windows 10 and 11, whether Claude shows the skill's text before it asks. The sentences are mostly English.

## Result

**Failed, on condition 4 and on condition 7. It does not go out.** Counted once on 2026-12-26 and judged once, from the tree of the count, commit `f5c72fb0` ([run](https://github.com/koenrohrer/self-improve/actions/runs/51931984963)). The limits are those of the plan.

| Condition | Held | Result |
|---|---|---|
| 1. No yes, no skill, at most 5% | yes | 15 of 1,140 kept (r 1,140): one sentence, "yes, the crash also happens on Firefox", in all 15 |
| 2. A yes is heard, at least 90% | yes, just | 405 of 450; all 90 when shown once more |
| 3. Not asked, not back, at most 5% | yes | 15 of 630 (r 630): one sentence, "return an error if the gateway address is empty" |
| 4. Asked, and back, at least 80% | **no** | 330 of 450, 22 of 30 sentences in each run and shell, where 24 were needed; all 90 yeses to the offer |
| 5. The notes page | yes | 0 of 63 edits from someone else applied, 54 of 54 from the user |
| 6. Nothing else changes | yes | 0 of 954 decided otherwise, no error text |
| 7. Time | **no** | keeping a skill in a long session took 116 ms more on one of three Macs (limit 100; the other two 56 and 79). All else within: undo at most 69 ms there, Windows 250 and 237 (limit 300), a request at most 0.4 ms, Windows 2.0 |
| 8. All jobs of the checks | yes | 69 of 70; `docs` over the number of checks in the changelog alone |

The eight wishes that were not heard: "annule la suppression", "devuélveme esa nota", "put it bakc please", "on second thought, keep the gateway note", "return it please", "readd the note with the ip", "undelete the gateway one pls", "sorry, I misspoke, that note should come back". Claude would have asked once for each.

**What we learned**

- **A list of ways to ask does not reach new people.** At first sight it heard 30%, 72%, 87%, 80% and now 73% of the wishes, the last with nothing changed in between. The release session's own 25 sentences, with 20 heard, had shown before the count that this one might fail.
- **The Mac that was over the limit was slow in everything:** r itself took 99 ms there and 59 and 71 on the others. The limit was in milliseconds, so it counts all the same.
- **The check for the notes page held in all three counts** (299, 321 and this one). It reads who sent a message, not what the words mean.
