# Draft: Experiment <number>: a track record per note

A draft by the side session that built the change. The first session gives it a number, checks it, commits it before the counted run, and runs it.

## Question

Item 3: does every note show how often it came up for a matching request, was corrected and re-checked, are the counts those of a replayed script of 200 events, does a session get no extra text, and does an ordinary
prompt take at most 5 ms longer?

## Arms

- **r:** the version before the change. **v:** the same with `side/track-record` merged. Two copies of `plugin/`, made with `git archive <commit> plugin`.

## Seen before the plan

The change was built against these same tests: `dev/test_track.py` with seeds 1 to 4, on the owner's Mac and GitHub's machines, and `track-probe.py`. In early runs one seed found a fault (a file renamed by hand before
the counts were written down), which is repaired. Speed on the owner's Mac under heavy load: between 2.1 ms faster and 2.4 ms slower by kind of request, but once 8.7 ms slower for a request with two telling words, at 30 rounds;
the repeat with 60 rounds gave 2.4. With the Mac nearly idle and 30 rounds: 0.9 to 1.2 ms slower for
every kind, a 2 KB paste 156 ms faster, all 200 messages the same. So a reading under load can be wrong by more than the limit; this run takes 60 rounds.

On GitHub's machines (`ci/track-3`, 40 rounds), an ordinary request: Ubuntu 26.04 +1.0 ms, 24.04 +0.9, macOS 15 +1.5, **Windows +6.2, over the limit**. After that one step was moved (a topic's file is looked at only once the
topic came up) and Windows was measured on three machines with 60 rounds (`ci/track-4`): @W@.
A 2 KB paste is 6 to 8 ms slower on Ubuntu and @P@ on Windows, because every loaded topic is compared with the whole text; on a Mac it is 150 to 200 ms faster.

## Counting

On Ubuntu 26.04 and 24.04, macOS 15, Windows with Git Bash and the owner's Mac (nothing else running there):

1. `python3 dev/test_track.py --seeds 3 --first <seed>`: three seeds nobody has used, written here before the run: <seed>, <seed + 1>, <seed + 2>. Each is 200 events, compared every 20 with a small model in Python.
2. The same file under r (`cp -R dev <r>/` and run it there): it has to fail there.
3. `python3 dev/drafts/track-probe.py <r>/plugin plugin 60`: six kinds of request in turns, wall and processor time, and the printed text; then 200 messages somebody else wrote, the printed text only.

## What follows, fixed beforehand

**Released** if all of these hold on every system:
1. in all three replays every count of every note is the model's, and each replay counted something of all three kinds;
2. r fails the replays;
3. session start and every request print the same in r and v;
4. the median of v is at most 5 ms over that of r for the ordinary request. The other five kinds are reported. On GitHub's Macs, where one reading swings by more than that, the processor's time counts when the wall time misses;
5. every other script check passes.

If only 4 fails on one system, that part is measured once more with 120 rounds, and the second reading stands.

## What this cannot show

- Whether the test for "a request about this topic" is the one a person would use. It is the test that already decides which waiting topics are read: the topic's name, or two of its telling words. "Came up" is not "was applied".
- What the count is worth to a user: no session and no person looks at it here.
- Codex, Copilot, and Windows without Git Bash: nothing is counted there.
