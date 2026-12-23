# Experiment 262: a note is found by requests that need it

**Counted:** r is `689ba924`, v is `2a2f4902` (branch `side/stack-133b`, one commit per change), run from the joint state `fc0400c1`. Paths under `dev/drafts/meaning-2/` are paths there; the same files lie here in `E262-set/`, and what changes from r to v in `E262-variant.patch`. Counted side by side with the other changes of 0.2.133.

Written before the counted run; the set in `set/` has not been scored. Item 7 of `dev/IMPROVEMENTS.md`: "of 100 requests that share no word with the note they need, at least 70 bring it up, and wrong notes do not rise; no download, no service". 0.2.132 (experiment 245) reached 53 and 42.

## Question

Does the prompt hook find at least 70 of 100 such notes, and bring up no more wrong ones than 0.2.132, when Claude writes eight example requests for a note in place of two lists of words, and the hook counts a word the more, the fewer topics have it?

## Arms

- **r:** the commit before this change in `side/stack-133`, which holds the changes of 0.2.133 one by one on 0.2.132: that of experiment 261 (`win-stop`, still to come; `a25fd684`, experiment 260, in the trial). It looks notes up as 0.2.132 does. `--alone` and `--with` take two lists of words; a telling word counts two, any other one; four within one note name its topic.
- **s** (v in the list of the round)**:** the last commit of `side/stack-133`, r with this change (`d3fe097c` in the trial; it is made anew on 261). `--with` takes eight requests that need the note; `--alone` is gone. Their words, without the small ones, and the note's own are kept in the same file, `related.txt`. The index, which is built when a note is saved or a session starts, holds points for each word: `26.4 * log(T / d + .5) / sqrt(log(T + .5))`, T the topics that have words, d those that have this word. A word of more than half the topics is left out. 100 points within one note name its topic. A request with more than ten known words needs 5 more points for each one above ten. A topic's bare name, and two of its key words where all its notes have words, need 60 of the 100 beside them.
- Notes with the two lists of 0.2.132 go on working, and `si.sh related` lists them, so the notes check gives them their requests.

## Seen before the plan

All on the tuning set (`dev/meaning/`; r's lists for it are in `tune/`): 120 notes, 120 requests by Opus, 100 by Sonnet, 200 ordinary requests of 12 words and 100 of 16 words on average, 60 requests that share words, 50 long ones, each six ordinary requests in one. Counted by the hook itself, in a trial of the probe with this set in place of the new one (`ci/meaning5-trial`, seeds 51 to 53, Windows Server 2025, Ubuntu 26.04, macOS 15): the counts were the same in all nine runs. An ordinary request took 2.0 ms less than with r on Windows, 0.8 to 1.0 less on Ubuntu, 0.6 to 0.9 less on macOS; without words 0.2 to 0.8 more. The long request was 0.03 to 0.11 s faster. By `judge.py` conditions 1 to 8 held there, with 70 of 120 for the first. That trial was on `da5403a6`. It was run once more on `9dd80d46` (`ci/meaning6-trial`, same seeds): every count the same in all nine runs, conditions 1 to 8 held; with words 1.7 to 2.0 ms less on Windows, 0.4 to 0.6 on Ubuntu, 0.7 to 0.8 on macOS, without words 0.1 to 0.4 more.

A trial of the counted run itself, on the commits of the stack (`a25fd684` and `d3fe097c`, seeds 7901 to 7903, run 51228140613 of `ci/count-meaning-trial`), with the tuning set cut to the size of the new one by a fixed rule: every sixth request by Opus and every second short ordinary request left out. All conditions held, the counts the same in all nine runs. With words by Opus and by Sonnet: found 38 to 71 and 32 to 71 of 100, second writer 36 to 48 and 29 to 63, ordinary 18 to 18 and 17 to 20 of 200, long ones 33 to 16 and 31 to 15 of 50, wrong 10 to 5 and 9 to 9, same 52 to 54 and 55 to 57. **Condition 1 held by one request and condition 3 by none to spare, on the set the rule was chosen on.** That either fails on the new set is a real possibility.

| | found, of 120 by Opus | found, of 100 by Sonnet | ordinary, of 200 short | of 100 longer | six in one, of 50 | wrong | same, of 60 |
|---|---|---|---|---|---|---|---|
| without words (r and s) | 1 | 0 | 26 | 21 | 40 | 37 | 41 |
| r, words by Opus | 48 (40%) | 36 | 9 | 12 | 47 | 13 | 52 |
| r, words by Sonnet | 38 (32%) | 29 | 11 | 12 | 44 | 16 | 55 |
| s, words by Opus | 86 (72%) | 48 | 4 | 16 | 20 | 7 | 54 |
| s, words by Sonnet | 89 (74%) | 63 | 7 | 13 | 21 | 9 | 57 |
| s with the lists of r, Opus | 58 (48%) | 41 | 12 | 9 | 15 | 14 | 50 |
| s with the lists of r, Sonnet | 52 (43%) | 36 | 6 | 12 | 15 | 7 | 56 |

- **No rule over the two lists of words reaches 70.** Tried: weights by rarity, adding up the notes of a topic, the length of a list, other thresholds, and a model with 24 weights fitted to this very set, which found about 50 at 8% ordinary requests.
- **The wording matters as much as the rule.** One wording of the instruction (`two of the eight by someone who is not an expert`) found 67 and 59% under a slightly looser rule, the present one 77 and 76% under that same rule. Each wording was written out once by each writer, so part of that is chance. **Expect the new set to give less than this table**, and with one writer perhaps less than 70.
- **A model finds its own requests more easily.** Opus's words find 72% of Opus's requests and 48% of Sonnet's. Real people are neither.
- **Notes with the lists of 0.2.132** are found more often right after the update. With Opus's lists three more of the 200 short ordinary requests bring one up, and two fewer of the 60 that share words do, until the notes check has renewed them.
- **Long requests** were a fault of 0.2.132 that nobody had measured: with six ordinary requests in one, about 80 words, it named a note for 94% and 90% of 200, 75% without words. The same 200 give 30% and 32% with s.

## Material

`set/`: 30 other topics, 120 notes, 100 requests by Opus and 100 by Sonnet that share no word with their note (`dev/meaning/words.py`), 100 short and 100 longer ordinary requests, 60 that share words. The notes and requests were committed (`a80475b2`, `83ac78b2`) before the rule was final. The words for them, `words-*` for s and `lists-*` for r, were written after the wording was frozen, by fresh agents that saw the notes and the instruction only; what each of them opened was checked. One constant (27.6 to 26.4) was changed while they wrote, on the tuning set alone. The session that built s has seen the names of the topics and, in a check of what the writers had opened, some fragments of three or four words of the `words-*` files. It has seen no request of the set and scored nothing on it.

## Counting

`probe.py <plugin of r> <plugin of s>`, SEED 7011, 7012 and 7013, on Windows Server 2025, Ubuntu 26.04 and macOS 15: nine jobs, `run.yml`, in one run of the checks workflow with all its other jobs, on a checkout that has s's plugin. SEED puts the topics in another order, which decides ties only: the runs repeat one result on three systems and are not independent samples. No session is started. `judge.py <folder>` reads the logs of all jobs of that run and applies the list below. Condition 9 is read from the logs of the 44 jobs that check the scripts (`scripts`, `hook-text`, `windows`, `windows-without-git-bash`, `copilot-windows`); `docs` and `page` are not among them. A run that lacks a line, or a job without a log, is a NO.

The row `six ordinary in one` takes every ordinary request of a set, dealt out over 50 long ones. The set has 200, so each long one here holds four, not six as on the tuning set.

## What follows, fixed beforehand

**Released, and item 7 closed,** if all of these hold in every run, with Opus's words and with Sonnet's, each by itself, s against r with the same writer. Limits on time hold for the median of the three seeds of a system.

1. **found is at least 70 of 100** (requests by Opus, as in experiment 245).
2. **Wrong notes do not rise:** `ordinary`, `ordinary, longer` and `six ordinary in one` together are not more than with r; and `ordinary` and `ordinary, longer` together, 200 requests, are at most 4 more than with r and fewer than without words.
3. `wrong` is not more than with r.
4. `same` is at most 1 lower than with r.
5. `found, second writer` is at least 10 more than with r.
6. Without words `found`, `same` and both kinds of `ordinary` are the same as with r.
7. An ordinary request takes at most 1 ms more than with r (3 on Windows), and no text that names no topic gets longer.
8. The long request of 40,000 letters takes at most 0.1 s more than with r, as a session's first and as a later one.
9. Every script check passes on all systems, and no part of the script is longer than 600 lines.

**If only 1 fails** and `found` is at least 15 more than with r with each writer, s is released as an improvement, and item 7 stays open with the numbers. If anything else fails, s is not released from this run.

The 4 in condition 2 is there because two requests in 100 are chance on sets of this size; the first half of the condition has no such margin.

## Not covered

- No session with a real model: whether Claude writes requests this good while it is busy with the user's work, and how often it leaves them out. That needs the owner's yes and would be an experiment of its own.
- No request by a person. All of the material is made up by two models.
- Notes in other languages than English, and homes with many more than 30 topics.

## Result

Counted on 2026-12-22 and 2026-12-23 with the other changes of the version ([run](https://github.com/koenrohrer/self-improve/actions/runs/51245053330)), judged once with `judge.py`:

```
condition 1: NO, opus 54 -> 69 of 100; sonnet 45 -> 77 of 100
condition 2: yes, opus all three 49 -> 26, single ones 13 -> 10, without words 30, long ones 36 -> 16; sonnet all three 51 -> 23, single ones 13 -> 10, without words 30, long ones 38 -> 13
condition 3: yes, opus 11 -> 10; sonnet 11 -> 6
condition 4: yes, opus 45 -> 49; sonnet 52 -> 54
condition 5: yes, opus 33 -> 48; sonnet 28 -> 68
condition 6: yes, r [1, 43, 12, 18], s [1, 43, 12, 18]
condition 7: yes, ms more without words, opus, sonnet: {'windows-2025': [0.5, -1.8, -1.2], 'ubuntu-26.04': [0.2, -0.7, -0.6], 'macos-15': [0.3, -0.7, -0.7]}, longer texts 0
condition 8: yes, s more, first and later: {'windows-2025': [-0.02, -0.03], 'ubuntu-26.04': [-0.07, -0.07], 'macos-15': [-0.06, -0.04]}
condition 9: yes, 44 of 44 jobs passed; they ran on v's plugin: yes; longest part 583 lines
only 1 fails; found at least 15 more with each writer: yes, released as an improvement and item 7 stays open (15 more)
FAILED: 1
```

Only the first condition fails, by one request with Opus's examples, in every one of the three counts (262, 265, 267). The change was not touched between them.

First condition missed by one; stood on experiment 259, counted again as 265.
