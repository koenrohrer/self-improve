# Experiment 281: how long the guard takes for 200 KB of ordinary text, and for a note

Written on 2026-12-24, before any timing with this script. It is about row 18 of `dev/IMPROVEMENTS.md`, "Faster hooks on long notes". Done when: "under 1.5 s for 200 KB, under 15 ms for a note (median, Mac)". Nothing in the plugin changes.

## Why it is timed again

The row rests on one reading on the owner's Mac for the made-up text of experiment 194 (0.9 s), seen before that plan and asked for by no condition. Five pieces of the repo's own documents took 0.3 to 2.2 s there, so at least one was over the limit. In the counted run of 194 the slowest of twelve took 6.1 s, over all systems and with four at a time.

## What is timed

`dev/drafts/long-notes-time/timing.py` starts the guard (`plugin/hooks/secret-guard.sh`) as its hook does, with a made-up home folder and one question at a time, and measures from the start of the program to its end. The plugin is that of `aa0d79cc` (0.2.135 as drafted), or of the commit that goes out as 0.2.135, if that is another; the result names it.

- **200 KB:** 12 pieces of the repo's documents at places drawn with the seed (whole lines, 200,000 bytes or a little more, always from commit `aa0d79cc`), and 4 texts made as in experiment 194. Each is asked once to see what the guard says, then 5 times for its median.
- **A note:** 5 ordinary notes, each 41 times.
- **A piece the guard refuses is left out** and another is drawn: the documents hold made-up secrets, and the guard stops at the first one, so its time says nothing about the whole text. How many were left out is reported. A piece refused because time ran out is not left out: it counts as a failure.

## Conditions, fixed beforehand

Seed 8791, once, on the owner's Mac.

1. **200 KB:** the median of **each** of the 16 texts is under 1.5 s, and each is let through in every one of its turns.
2. **A note:** the median of **each** of the 5 is under 15 ms, and each is let through.

The row says "median" and not of what. Here it is the median of the turns of one text and not of all texts together, the stricter reading: a slow text cannot hide behind quick ones. The middle over all texts is reported, and decides nothing.

If both hold, the row is done. If one does not, it stays "part done" with the numbers of this run, and the limits stay as they are.

## A quiet Mac

The script stops before it asks the guard anything when the load of the last minute is over 1.5, and prints no result. It may then be started again with the same seed. Once it has begun it is not repeated because of its result. If something else is seen to disturb it, both runs are reported and the first one counts.

A job that fails only on its own time limit, in code the change does not touch, is started again once, and both results are reported. Here there is no such job: the script has no limit of its own.

## Tried before

Only with stand-ins for the guard, never with the real one: a good one, one slow on long texts, one slow on notes, one that runs out of time, one that refuses everything and one with an error text. The script said yes to the good one alone. The texts were made once with seed 1 (`DRY=1`), without asking the guard. No seed of this plan has been used.

## Not tested

Other computers, Linux and Windows; several hooks at once; edits instead of whole files; ask mode with lines the user told, where a second check runs behind this one; the other hooks (start, prompt, page); the time Claude Code itself adds; texts over 200 KB; pieces with a secret in them.

## To run it

On the quiet Mac, from the top of a checkout, with `out` for an empty folder. It took no reading yet, so how long it runs is not known; with every text at the limit it would be about two and a half minutes for the long texts.

```
mkdir out && git archive aa0d79cc plugin | tar -x -C out
HOME="$PWD/out" SEED=8791 python3 -I dev/drafts/long-notes-time/timing.py out/plugin .
```

## Result

Run once on 2026-12-24 with seed 8791, on the owner's Mac (macOS 26.6.2, arm64, 10 cores, bash 3.2.57), with the plugin of `aa0d79cc`. That is byte for byte the plugin of the released 0.2.135 (`2f6c770c`). The script and all it printed lie in `E281-set/` (`timing.py`, `result-8791.jsonl`); before, the script lay in `dev/drafts/long-notes-time/`.

```
condition 1: yes, 200 KB under 1.5 s for each of 16 texts
condition 2: yes, a note under 15 ms for each of 5
ALL HOLD
```

| | texts | median of each, from | to |
|---|---|---|---|
| 200 KB of the repo's documents | 12 | 720 ms | 1,182 ms |
| 200 KB made up as in experiment 194 | 4 | 821 ms | 828 ms |
| a note | 5 | 6.9 ms | 12.4 ms |

The middle over the 16 long texts is 956.5 ms. The slowest single answer took 1,193 ms. All were let through in every turn. 9 pieces with a made-up secret were refused and left out, as planned.

The load of the last minute was 1.05 at the start and went up to 1.67 while it ran. The plan asks for a quiet Mac at the start only; the run was not repeated.

**Both conditions hold,** so row 18 of `dev/IMPROVEMENTS.md` is done, on one Mac only. Nothing in the plugin changed. The 2.2 s that one piece took before experiment 194's plan was not seen again; these are other pieces, asked one at a time, and why that one was slower was not looked into.
