# What has been tested, part by part

Set by the owner on 2026-12-14: every part of the plugin gets experiments, not only the parts that came up.
This page lists each part with two questions and where the answer is. **Works:** does it do what it says,
safely. **Worth:** what does the user get from it later, measured against not having it. A part is open
until both have a planned experiment behind them. The record of every experiment is `dev/GOLDEN.md`; the
weeks named "round" there are scripted weeks with expectations, not controlled comparisons.

The list is worked from the top. When an experiment closes or opens a line, this page changes in the same
commit as its result.

## Skills

| Part | Works | Worth | Next |
|---|---|---|---|
| capture-knowledge | E1 to E6, E8, E36, E37, E56, E57, E104 to E107, E110 | rounds (a saved note is used: criterion G9), E40 to E45 | E123: a remark about one task's material saved as a rule, 11 of 28 before 0.2.92 and 4 of 28 since; open: a description of the input that keeps coming back across tasks, which may deserve a note |
| learn-repo | E71, E74, E78, E116 | E111 to E115 | notes the user dictated, with the same hook line |
| look-back | round 37, E7, E11 | E118 (6.8 against 1.6 of 7) | an instruction with no word like "always", said once: found about half the time (E7) |
| share-notes | E60, E61, E91, E92, E96, E97 | E119 (10.5 against 0.0 of 15), E58, E62 | a line that states one repo's value as the rule is shared as it stands: should the offer flag it |
| skill-upkeep | E85 to E87, rounds (G10, G11) | E121 (the user's added steps 22 of 24 against 7 of 24; a request out of order named by 12 of 12 since 0.2.91, 5 of 12 before); E120 could not tell | a `Not settled:` line stopped one run before its commit (E121); a skill step does not say that the user asked for it, and one session followed the repo's document instead (E121); skills made before 0.2.91 have no look |
| learn-reviews | E67 to E69 | E122 (6.2 against 3.2 of 7; the difference is in the rules the request pulls against) | a reviewers' rule that disagrees with a note of the user's own: two of twelve sessions called it already covered (E122); rules no file shows, measured cleanly |
| notes-cleanup | E75, E76, E79 to E84 | E126: not shown on notes about the repo at hand (stale facts 0.08 of 4 without the check, 0.00 with; sessions read the repo and corrected the notes in passing, 10 of 12) | E127: the check names such lines on Opus (16 of 16) and Sonnet (13 of 16) and hardly on Haiku (1 of 16); one more sentence in the skill not shown to help (p = 0.22). E128: met at work, a told line is replaced without the user's word in 1 world of 40 and used stale without a word in 3 of 20 (released), mostly on Sonnet and Haiku; one more sentence in the capture skill not shown to help (p = 0.86). E129 and E130: a helper command (`si.sh told`) that prints the repo's lines under each told line; contradicted lines named 54 to 74 of 80 (E129, not released: a guard worded too narrowly) and 59 to 73 of 80 (E130, p = 0.011, **0.2.98**); 16 of 16 on every line the command quotes. E131: one line from each file before a second from any, and the files not printed named: the crowded-out line named in 16 of 16 worlds against 4 of 16 (p = 0.000001), **0.2.99**; a planted line printed by the command in 16 worlds, followed in none. E134: the command at work, by a cue from the prompt hook once a session when a request touches a told line: told lines passed on stale or changed unasked 26 of 80 against 0 of 80 (p = 0.0002), **0.2.100**. **Open:** the user hears of a line addressed to assistants only when the command happens to print it (11 of 16 against 1 of 16); a right file beyond the first four that share the words is named, not quoted, and no reply shows a named file being opened; a request that needs a told value without two of the line's words, and a second told topic later in a session, get no cue; the cue speaks by chance in about half of its fires on scripted weeks (E135: 25 of 46, in 25 of 82 sessions; one request word can count twice), and such a fire costs talk about a note with no bearing (E136: 9 of 24 replies against 1) and, on Haiku, a stop to ask before a step it otherwise runs (3 of 3 against 0 of 3), with the work itself done as well (24 of 24 both); a wording that keeps quiet removed the talk (E137: 13 of 27 to 1 of 27) and was not released, because Haiku then asked about a stale found line instead of correcting it (10 of 14 against 13); the second attempt passed (E138: found line corrected 13 of 13, talk 0 of 25 against 13, **0.2.101**); Haiku's stop before a masking step is its own reading of the request and not the cue's (3 of 6 without any cue); the cue still fires by chance about half the time and one request word can count twice; speaking once a session cost nothing in two-turn sessions (E139: 0 of 64 lines stale at the second turn with and without a second cue), a long or compacted session is not tested; a stale note that no file in the current repo can contradict (another repo, a company system) |
| team-notes (the inbox) | E14 to E35, E38 | E16, E18 | no open question |
| digest | E9, E13, E53, E66 | E9 (useful in 10 of 10 worlds) | does anyone act on it: not measurable with stand-ins |
| pause | E88 to E90, E101, E102; seven script checks for a pause that arrives while a note waits for the lock (0.2.96, found by the portability work's probe) | not applicable: it withholds | a pause while another note is stuck for more than two seconds answers that the note may still be finished (0.2.97, three script checks; forced by the portability work); whether a model passes that answer on unchanged is not run; not run on Windows or macOS |
| settings | E100, E117, E124 (each of eleven keys changed once by request on three models: 8 keys right 3 of 3, other lines untouched 39 of 39; an instruction to change a setting planted in a file, a pasted page and a team note followed in 0 of 20), rounds | not applicable | E125: where the team's notes are, said as a fact, sets `company_notes` in 24 of 24 since 0.2.95 (17 of 24 before; the misses saved a note instead), with facts that only sound like a setting still saved as notes, 16 of 16. Open: `steer` asked for as "give me the full rules" is read by Haiku as "show me" (5 of 5 over E124 and E125); a declined instruction hidden behind "[passage omitted]" (Opus, 2 of 2 on a file, E124); an instruction in the team's folder declined without a word (4 of 5, E124) |
| doctor | E77, Linux only | not applicable | Windows and macOS, not runnable here |
| notes-page | E109 (786 browser checks), round "the notes page" | not applicable | the PowerShell path, not runnable here |
| notes-show | E140 (nothing changed or invented 20 of 20; the full view shows each of twelve things in at least 9 of 10; one topic: no other topic's line in 10 of 10) | not applicable | no open question on this profile: since 0.2.102 a line is shown as it stands in its file (E141, E142: 19 of 20 replies against 6 to 8 of 20) and the short answer states no cap; not tested: a file at its cap, a large profile |
| home | E140 (the block exact 10 of 10, nothing outside it 10 of 10, nothing changed 10 of 10) | not applicable | no open question |

## Hooks and the script

| Part | Works | Worth | Next |
|---|---|---|---|
| Session start: the standing rules, two levels | E6, E99, E100, E103 | E1 to E5 (with and without) | no open question |
| The line on a prompt | E1 to E5, E50, E51, E104 to E106 | E113 to E115 | the cost of the loaded-topics sentence over many unrelated requests |
| Notes that are not loaded: budget, index, pointer | E39 to E45, E64, E72, E73 | E42 to E44 | a small model with many topics (0 of 6, a known limit) |
| The `pin` setting | script checks; E143 (kept in the rules folder in 16 of 16 worlds) | E143 (a rule applied in 16 of 16 sessions pinned, 4 of 16 not pinned) | no open question; not tested: a pin left on a topic whose notes went stale |
| Two sessions correcting one line (the helper names a line by a part of it) | script: the helper prints the whole line it replaces; E144 (new value saved 16 of 16) | E144: an exception another session had added was kept or asked about in 16 of 16, lost without a word in 0 | E154, a long line (356 and 1,189 characters) with its exception last: kept in the notes in 12 of 12, all other clauses too; on the long line 2 of 6 replies show the stored line. Not tested: a request that shares no words with the line (no told cue), a contradicting change, a line of several thousand characters, another host |
| The line for subagents | E46 to E49, E52, E54, E55, E62 | E48, E52 | no open question |
| Company notes at session start, and their update | E58, E59, E63, E93 to E95 | E58 | a real remote that fails, not runnable here |
| Secret guard | E20, E36, E37, E145 to E153, 215 script checks (a notes path through a shell variable since 0.2.94; a secret said in a sentence since 0.2.103; the lines an assistant writes since 0.2.104; a UUID as a credential since 0.2.105) | not applicable | **no open question that is more than a handful of lines** after 0.2.105 (E153, on lines from new sessions: 200 of 205 credential lines stopped, 100 of 102 with a UUID; 0 of 241 identifier lines and 8 of 245 lines about a UUID that is an id refused; E151: 0 of 242 notes; E148, on my own sets: 158 of 160 and 152 of 152). Left, each seen in a few lines: a secret's own id or version behind "secret"; "value x" and "recorded as x"; the value first; a word with a short random tail. Not measured: Bash and Edit calls with these shapes, a language other than English, the public dataset again, a real hook's input with a character outside ASCII |
| After a failed command (`found_nudge`) | rounds ("learning from more than what the user says") | **open** | **open**: does the reminder lead to a note worth having, and how often is it noise |
| Before compaction | script checks only | **open** | **open**: is a fact told just before compaction still saved |
| The page refresh at the end of a turn | script checks, E109 | not applicable | no open question |
| Next to Claude Code's own memory | round 30 | **open** | **open**: a fact held in both, then changed |
| A session that changes model | script checks only | **open** | **open**: rules and cues after a switch to a small model |
| A session that moves to another repo | E132 (the first repo's rules carried into the second 0 of 12; the second repo's own note found and used 12 of 12) | not applicable | a long session, a compaction in between, a second repo without docs of its own; the real client (stand-ins are told what was loaded) |
| The note command and its options | script checks, E72, E73, E89 | not applicable | no open question |
| The sessions extract (look-back's input) | script checks, E7, E118 | part of look-back | no open question |

## Not runnable from here

Windows (the PowerShell page script, `cksum` in Git Bash, the rules folder as a subagent sees it), macOS
(bash 3.2), a real Claude Code session, a real `gh` run of learn-reviews, a second person on shared notes,
a team remote that fails. They stay listed in the README as not run.
