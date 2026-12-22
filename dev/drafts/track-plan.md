# Draft: Experiment <number>: a track record per note

A draft by the side session that built the change. The first session gives it a number, checks it, commits it before the counted run, and runs it.

## Question

Item 3: does every note show how often it came up for a matching request, was corrected and re-checked, are the counts those of a replayed script of 200 events, does a session get no extra text, and does an ordinary
prompt take at most 5 ms longer?

## Arms

- **r:** the version before the change. **v:** the same with `side/track-record` merged. Two copies of `plugin/`, made with `git archive <commit> plugin`.

## Seen before the plan

The change was built against these same tests: `dev/test_track.py` with seeds 1 to 4, 11 and 12, on the owner's Mac and GitHub's machines, and `track-probe.py`. In early runs one seed found a fault (a file renamed by hand before
the counts were written down), which is repaired. Speed on the owner's Mac under heavy load: between 2.1 ms faster and 2.4 ms slower by kind of request, but once 8.7 ms slower for a request with two telling words, at 30 rounds;
the repeat with 60 rounds gave 2.4. With the Mac nearly idle and 30 rounds: 0.9 to 1.2 ms slower for
every kind, a 2 KB paste 156 ms faster, all 200 messages the same. So a reading under load can be wrong by more than the limit; this run takes 60 rounds.

On GitHub's machines, an ordinary request:
- Ubuntu +0.9 to +2.1 ms, macOS 15 between -3.9 and +1.5.
- **Windows was over the limit at first:** +6.2, then +5.3, +2.4 and +7.3 on three machines. The time went into comparing the request with every loaded topic and into looking at each topic's file. Now the topics are compared only
  when a word of the request is in the list at all (20,000 made-up requests: none skipped that was about a topic), and a file is looked at last.
- After that (`ci/track-7`, three Windows machines, twice 100 rounds each): difference of medians +3.6, +4.2, +5.5, +6.3, +2.1, +4.2; median of the differences in pairs +3.5, +2.9, +4.3, +3.7, +3.6, +3.7. The old version against a
  copy of itself gave -4.2 to +0.9 by the first and -0.1 to +0.4 by the second. So the second is the one to count with; that was decided **after** both had been seen, and by the first two of six readings are over 5.
- The other probe run of that day on Windows, 40 rounds: ordinary +2.4 by medians and +5.1 in pairs.

A 2 KB paste is 6 to 17 ms slower on Ubuntu and 11 to 24 ms on Windows, because it does contain words of the topics and each is compared with the whole text; on a Mac it is about 150 to 200 ms faster (the repair of the long requests).

## Counting

On Ubuntu 26.04 and 24.04, macOS 15, Windows with Git Bash and the owner's Mac (nothing else running there):

1. `python3 dev/test_track.py --seeds 3 --first <seed>`: three seeds nobody has used, written here before the run: <seed>, <seed + 1>, <seed + 2>. Each is 200 events, compared every 20 with a small model in Python.
2. The same file under r (`cp -R dev <r>/` and run it there): it has to fail there.
3. `python3 dev/drafts/track-probe.py <r>/plugin plugin 60`: six kinds of request in turns, wall and processor time, and the printed text; then 200 messages somebody else wrote, the printed text only.
4. `python3 dev/drafts/track-probe.py <r>/plugin plugin 100 ordinary`, and the same with r against a copy of r, on three machines of each GitHub system and on the owner's Mac.

## What follows, fixed beforehand

**Released** if all of these hold on every system:
1. in all three replays every count of every note is the model's, and each replay counted something of all three kinds;
2. r fails the replays;
3. session start and every request print the same in r and v;
4. for the ordinary request the median of the differences in pairs is at most 5 ms on every machine of part 4, and r against its copy stays within 1 ms (otherwise the machine is too restless and is measured once more). The
   difference of medians and the other five kinds of request are reported and do not decide;
5. every other script check passes.

If 4 fails, it is not released as it is: the counting in the prompt hook has to get cheaper first.

## What this cannot show

- Whether the test for "a request about this topic" is the one a person would use. It is the test that already decides which waiting topics are read: the topic's name, or two of its telling words. "Came up" is not "was applied".
- What the count is worth to a user: no session and no person looks at it here.
- Codex, Copilot, and Windows without Git Bash: nothing is counted there.
