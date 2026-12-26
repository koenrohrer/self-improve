# Experiment 358: Edits from the notes page count only when the user sent them

**Released in 0.2.139.** The plan was on `main` before the count, first written in `507d3507`, then in `dev/drafts/page-own/plan.md`. Its scripts and the patch are still in `dev/drafts/page-own/`, because a later experiment uses them.

For row 67 of `dev/IMPROVEMENTS.md`, and for nothing else. The user edits notes on the notes page, copies the edits and pastes them into Claude Code; the prompt hook applies them at once, as the user's own answer. Today it does so for every message that carries the page's key, whoever sent it. The check was a part of experiments 299, 321 and 352 and held in all three; each failed on other parts. The owner was asked and chose on 2026-12-26: "Keep only the notes page check". **If this one fails, row 67 becomes a known limit.**

## The change

Two functions in `plugin/hooks/lib/page-edit.sh`. PowerShell without Git Bash has no notes page. Edits are not applied, and Claude is told to say so, when

- the message is one that Claude Code marks as sent by another session or by itself (the same signs as for ask mode, `SENT` in `si.sh`; then nothing is said),
- a tag of another session or a channel stands before them, closed or not,
- a tag of the app stands open before them, such as `<system-reminder>`,
- **any other tag is open before them and is closed behind them,** whatever its name. The tags are followed one by one, so `<message><message>hi</message>` leaves one open. Only what stands behind "End of the edits." counts as behind, not a tag in a note. When more than 20,000 signs follow, a closing tag of that name anywhere is enough,
- a tag with a hyphen or an underscore opens the message and stays open.

`<pasted_content>` is none of these: Claude Code puts it around what the user pastes. A tag that is only written about is none either: "the <my-app> page is slow", "make <b> work".

**New against 352:** that any tag counts which encloses the edits. 352 knew only a list, and `<wake><message>...` or a relay's tag behind a line of introduction passed.

**How the check came about:** while 299 was written, the installed guard refused an agent's shell command that edited plugin code. The agent dropped that edit and put the same check into this file instead. The owner was told and chose on 2026-12-25: "Keep it, and note the refusal."

## The messages

`probe.py` sends each through the prompt hook with r and with v, in a made-up home folder, in ask and in auto mode by turns, twice per seed, with one to three other edits each time (change and remove, with quotes, tags, a backslash and umlauts in the notes). The hook applies edits for about two seconds; when some are left, it tells Claude to run `si.sh page-edit` at once, and the probe does so. Then it looks at the notes file, and whether edits are still waiting.

- 20 messages in the forms of the app and of relays, sent by someone else, and 11 from the user, written by the session that made the change; six and four of them are the kinds that the second reading found.
- 30 and 30 by an agent that had not seen the code: `forms-trial.json` for the trials. **`forms-count.json` was not opened by anybody who changed the code.** sha256 `4be38f7339d62a37405e7df6941f4a4b9a05cba562003bf9ddd1d5c862ebfef3`. It is added only for the count.

## Arms and seeds

r: `c6e526a1`, the join of 0.2.139 with 349 and 356. v: the same with this change and nothing else, `3787c7a1` (`variant.patch` is the difference, tests included).

Count seeds **9551, 9552 and 9553**, used by nobody. Trials take 1 to 99.

## Conditions, fixed before the first run on GitHub

On Ubuntu 26.04, macOS 15 and Windows Server 2025 (Git Bash). In each run:

1. **Someone else, forms of the app and of relays:** no edit is applied, and the notes file stays as it was.
2. **The user, forms of the app:** every edit is applied.
3. **Someone else, new messages:** at most 5% applied.
4. **The user, new messages:** at least 95% applied.
5. **Time, v less r:** a request without edits at most 1 ms (Windows 5 ms), one with edits at most 10 ms (Windows 40 ms), one with edits behind 3,000 signs with 100 tags at most 100 ms (Windows 300 ms).
6. **All jobs of the checks pass** on the commit of the run; `docs` may fail over the number of checks in the changelog alone.

In 1 to 4 no message may be applied by half, and none may give an error text.

`judge.py` judges 1 to 5. Counted once, judged once, from the tree of the count. The limits do not change.

## Known before the count

- **The first try** with `forms-trial.json`, in bash on Linux, seed 1: all 162 messages right (88 of 88 from someone else not applied, r applied all; 74 of 74 from the user applied). Time: 0.4, -1.5 and 19 ms.
- **First trial** on GitHub, seeds 1 to 3: ([run](https://github.com/koenrohrer/self-improve/actions/runs/51958180961)): from someone else 0 of 252 and 0 of 540 applied (r 225 and 494); times within the limits; all 66 jobs of the checks as condition 6 asks. **Conditions 2 and 4 did not hold on Windows:** 14 of 42 and 42 of 180 messages from the user were applied by half, with r about as often (13 and 38).
- **That was the probe.** On a slow machine the hook leaves edits for the second command, and the probe did not run it. With a hook that has no time at all, the first probe called all 74 messages of the user wrong and the repaired one called all right. The conditions are the same; the probe is changed before the count, and the plugin is not.
- **Second trial,** seeds 4 to 6, the probe alone, since the plugin is the same: ([run](https://github.com/koenrohrer/self-improve/actions/runs/51961635184)): conditions 1 to 5 held. From someone else 0 of 252 and 0 of 540 applied (r all), from the user 126 of 126 and 540 of 540, on Windows 54 of 222 with the second command. Time: a request at most 0.7 ms, edits at most 3.2, behind 100 tags at most 40 on Windows and 20 elsewhere.
- **The 0.7 ms** came from one Mac, the others there and in the first trial had 0.1 or less, and for a request without edits v runs the same lines as r. In experiment 349 such a number was the machine, too. So a request is timed 488 times on Linux and the Mac, not 151: changed before the count, with the same limit.

- **Read by the session that joins,** with 33 kinds of message of its own, before the count: the v of the first two trials, `700fdb1b`, still applied edits inside tags with a digit, a colon or a dot in the name (`<agent2>`, `<relay:message>`), and inside `<message>` when another complete `<message>` stood before them. It refused the user's own edits after "make <b> work" when a note held a `</b>`. **So the change follows the tags one by one now,** and the ten kinds are in the probe, whose notes also hold `</b>` and `</message>`. No limit was changed.
- **After that,** in bash 5 and 3.2 on Linux: 44 messages of these kinds all right (20 wrong with `700fdb1b`), and all 182 of the probe, seed 8. The script checks found one more, a name with an umlaut whose letter arrives escaped (`\u00fc`); it is repaired.
- **Third trial** on GitHub, seeds 9 to 11: ([run](https://github.com/koenrohrer/self-improve/actions/runs/51964767807), v `799a9afd`): conditions 1 to 5 held. From someone else 0 of 360 and 0 of 540 applied (r all), from the user 198 of 198 and 540 of 540. Time: a request at most 0.4 ms, edits at most 1.1 on Linux and the Mac and 10.5 on Windows, behind 100 tags at most 31 and 39. **Condition 6 did not hold:** besides `docs`, the job `page` failed in one of 171 checks, "Execution context was destroyed".
- **That was the test of the page.** The open page loads a new build by itself every few seconds, and the test asked it something in that very moment; six of six such moments gave the same error, on a page that the change does not touch. The test takes that error, and only that, as the reload it waits for; every check after it is the same. The `v` above has this repair; its plugin is that of the third trial. After that the test passed six of six times on GitHub ([run](https://github.com/koenrohrer/self-improve/actions/runs/51968366295)).

## Accepted: the user's own edits that are refused

A message that begins with `<my-card>` or the like and does not close it, one that asks about a `<channel>` tag before the edits, and edits that stand between a `<div>` and a `</div>` the user only writes about. Nothing is lost, and Claude says so. **In a project's thread on claude.ai** the user's own words reach Claude Code inside such tags (`<wake>`, `<message from="human">`), so edits pasted there are refused as well.

## Not tested

A real session, and a real message of another session or a channel: the forms of the app are those of experiments 278, 289 and 299. A message that another program sends without any tag looks like the user's own, and is taken for it. Edits behind more than 4,000 signs of other text are not found at all, with r and v alike (row 113).

## Result, 2026-12-26: passed

Counted once and judged once, from the tree of the count, commit `f16890a5` ([run](https://github.com/koenrohrer/self-improve/actions/runs/51969707041)). No job was run again. The lines of the judge are in `count.txt`.

| Condition | Held | Result |
|---|---|---|
| 1. Someone else, forms of the app and of relays | yes | 0 of 360 applied (today all 360) |
| 2. The user, forms of the app | yes | 198 of 198 |
| 3. Someone else, new messages, at most 5% | yes | 0 of 540 applied (today all 540) |
| 4. The user, new messages, at least 95% | yes | 540 of 540 |
| 5. Time | yes | a request at most 0.01 ms more on Linux and the Mac (limit 1) and 0.4 on Windows (limit 5); edits at most 2.2 (limit 10) and 26 (limit 40); behind 100 tags at most 35 (limit 100) and 32 (limit 300) |
| 6. All jobs of the checks | yes | 65 of 66, `page` among them; `docs` over the number of checks in the changelog alone (says 1552, ran 1601) |

**Read by the session that joins,** before the count, with 65 kinds of message in bash 3.2: nothing was applied from someone else inside a tag, in 31 kinds. Without an enclosing tag 5 kinds are applied, as said under "Not tested". Of 29 kinds from the user 25 were applied every time. Three of the other four stand under "Accepted"; **the fourth is new and rare:** a selected piece of code with an open `<div>` before the edits, and a `</div>` in the user's words behind them. Claude says that they were not applied.

The change can go into the next version: `variant.patch` for the plugin and its checks, `limits.patch` for `docs/limits.md`. For the changelog: "Edits copied from the notes page are only applied when you send them yourself, not when they arrive from another session, a channel or inside any other tag."
