# Draft: a long paste on Windows is read as far as before, in under a second (row 40)

Not counted. Trials used no seeds or seeds 1 to 9; the count takes 6451, 6452 and 6453, which nobody has used.

## Question

Since 0.2.131 the hook reads only the first and last 6,000 characters of a long paste in Git Bash; before it was 16,000. Can it read 16,000 again and stay under 1 second, with every answer the same?

## Arms

- **r:** the plugin of `2f6c770c` (0.2.135). **v:** the commit under test.
- **What is different.** In Git Bash, for a request over 4,000 characters, one `awk` tries the hook's patterns at once (`look_once` in `lib/prompt.sh`). Bash took 0.1 to 0.4 s for each pattern. Every other request, and every other system, matches as before. Words are compared as a list of different words, not in the whole text.

## Seen before the plan

- Run 51682466202, two machines, r set back to 16,000 characters: 3,872 and 2,128 ms for 500 KB. Half of it was the search for words of told notes, the rest one pattern after another. **With 6,000 characters r took 1,645 and 915 ms in a home with notes**: experiment 230 had measured an almost empty home, and r misses the limit too on a slow machine.
- Run 51685002543, three machines: 500 KB of a log 907, 866 and 1,600 ms with r, 360, 364 and 633 with v. 500 KB of many different words 429, 416 and 778, and 299, 299 and 525.
- New checks in `dev/test_si.py`: a rule 10,000 characters from the start or from the end gets the same answer in Git Bash as elsewhere. Both fail with r's plugin (run 51687496628). 21 kinds of cue in a long request get the same answer.

## What follows, fixed beforehand

**Released** if all of these hold (`judge.py`, conditions 40.1 and 40.2):
1. on every machine of the count v's median for both pastes of 500 KB is under 1,000 ms;
2. **every answer the same:** on fresh requests, long ones among them, v in Git Bash gives the answer and leaves the files that the plugin with 16,000 characters gives, with no difference at all (`same.py`: 120 requests per seed; the answer, the exit status, the error output and the contents of every file after each request);
3. the script checks pass on all systems.

**What condition 2 leaves open, settled on 2026-12-24 before the comparison was first run on GitHub.** The condition itself is unchanged.
- "The plugin with 16,000 characters" is 0.2.135 with that one number changed. It then takes the request out of the input the plain way, as before 0.2.131.
- The systems: Git Bash on Windows, and Linux set to match as Git Bash does (another awk). Linux and a Mac as they are, where v must not differ either.
- The new way must be taken: per seed in Git Bash, and on Linux set to it, by at least 90 of the 120 requests (awk) and 15 (cut out without a look at the middle), and awk must never fail to answer. A copy of v that writes this down is run next to v and must answer the same.
- The requests must be able to tell: per seed 0.2.135 as released, with 6,000 characters, must differ from r at least once.

## What this cannot show

GitHub's machines are not a work laptop. The middle of a paste over 40,000 characters is read by nobody, on any system, as before.
