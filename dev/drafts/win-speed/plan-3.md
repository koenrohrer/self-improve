# Draft: the track record costs a request at most 5 ms on Windows, and is kept without Git Bash (row 3)

Not counted. Trials used seeds 1 to 9; the count takes 6451, 6452 and 6453, which nobody has used.

## Question

On Windows an ordinary request takes 3.6 to 6.5 ms longer with the track record (experiment 234); the limit is 5. Without Git Bash nothing is counted. Can both be brought to the definition: the same counts as a replayed script of 200 events, no text in the session, at most 5 ms?

## Arms

- **r:** the plugin of `2f6c770c` (0.2.135). **v:** the commit under test. **none:** v without the record in the prompt hook.
- **With Git Bash.** The hook no longer reads `lib/track.sh` for a request; the two functions it needs stand in `lib/related.sh`. It first looks which words of the request the topics know at all, and stops when there are none.
- **Without Git Bash.** `win/track.ps1` keeps the same files with the same counts, and there are `track` and `checked`. The prompt hook writes down only which of the notes' own words a request has. Which topics that makes is worked out when the turn ends, which nobody waits for. The hook no longer loads the check for secrets, which it does not use. That saves 28 to 45 ms, more than the record costs, so condition 2 alone would hide what the record costs. The judge prints that too. In the trial it was 4.1 to 6.5 ms, so by itself it is not under 5 on every machine.

## Seen before the plan

- Run 51682466202: 4.5 and 2.9 ms with r, of which 9.1 and 5.5 while traced for reading `track.sh`.
- Run 51685002543, three machines with Git Bash, v less none: 0.7, 1.7 and 2.1 ms.
- Run 51687376151, without Git Bash: 200 events with seeds 1 and 2, every count the model's, on 5.1 and 7. But 26 and 29 ms more for a request. Nearly all of it was one function (run 51690563322), which now runs at the turn's end. With that, one pattern and no check for secrets: on four machines v took 33 to 48 less 4 to 7 ms, so 28 to 42 ms less than r (run 51696987787).
- The new checks fail with r's plugin (run 51687496628).

## What follows, fixed beforehand

**Released** if all of these hold (`judge.py`, conditions 3.1 to 3.4), on every machine and for each seed:
1. with Git Bash an ordinary request takes v at most 5 ms longer than none (median of 40 pairs, each the best of three);
2. without Git Bash it takes v at most 5 ms longer than r, on PowerShell 5.1 and on 7. r is the version before the record there, so this is the definition's "than before";
3. 200 random events end with the model's counts, with Git Bash, PowerShell 5.1 and 7;
4. the prompt hook's text is the same with and without the record;
5. the script checks pass on all systems.

## What this cannot show

No topic moves out of the session without Git Bash, so that kind of event is left out there. `claude -p` ends before the turn's end is worked out; the count is then made at the next session's start. The machines are GitHub's.
