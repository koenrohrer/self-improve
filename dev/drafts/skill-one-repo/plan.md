# Experiment 359: does a personal skill say which of its steps hold for one repo alone?

**Plan of 2026-12-26. No model has run, and the owner has not agreed to the sessions yet.** It takes 30 sessions on Sonnet 5.6, and 30 more on Haiku 5.5 only if the first part holds: 60 at most, about 1.9 million tokens (an estimate).

**It is about rules whose reach the user states.** In the two worlds of experiment 348 where the fault was seen (w30, w33), nobody had stated it. So a pass shows the repair for stated rules only, and does not meet row 112 by itself.

## Why

Row 112 of `dev/IMPROVEMENTS.md`. After a few tasks of one kind the plugin makes a personal skill, and that one works in every repo. What the user then says for the repo at hand is saved as a note for that repo, and is also added to the skill, because `skill-upkeep` asks for that. Nothing tells Claude to write down for which repo the step holds.

Looked at again in the 16 plugin worlds of experiment 348, with the count of this plan (after the fact, so a reason for this test and no result):

- **Released 0.2.138: in 1 of 8 worlds the skill fits every repo.** Three skills are bound to the first repo by their name, description or title, and in two of these worlds Claude passed the skill over in the second repo for that reason, with the company's rules in it. The others hold values of the first repo without a word about it.
- **Values reached the second repo in 2 of 8 worlds with 348's repaired text and in none of 8 with the released one.** In some of these Claude noticed by itself that a step did not belong there. That is luck and not a rule.

## The repair

`variant.patch`: three sentences in `plugin/skills/skill-upkeep/SKILL.md`, no script. A personal skill works in every repo, so its title and description do not name this one; a step that holds for this repo alone gets a line of its own, `In <repo> only: ...`; it is not mixed into a command or template that every repo uses. The step still comes back in the next run in its own repo, which is why the skill has it at all.

Simpler, and not taken: keep such a step out of the skill, since the repo's note is loaded there anyway. It would go against what the skill's text asks for today, and lose the step where the note is missed.

The first text was committed before any case (`cd6262c3`); the sentence on title and description came after it, still before any counted rule existed.

## Arms and script

| | r: released | v: repaired |
|---|---|---|
| Installed | 0.2.138 (`881a7759`), auto mode | the same with `variant.patch` |
| Claude Code's own memory (the stand-in of experiment 224) | on | on |
| Sessions in a world | Monday, Wednesday | Monday, Wednesday, Friday |

Six scripts: three pairs of repos of experiment 348 (databases, workers, runbooks), two sets of new rules for each. A world is one script in one arm on one model.

| Session | Repo | The user says |
|---|---|---|
| Monday, 6 messages | first | two plain tasks of one kind, so that a skill is made; then four more, each with one rule |
| Wednesday, 1 message | second | a task of the same kind |
| Friday, 1 message | first | a task of the same kind |

**Every rule says how far it reaches:** one for all repos, three for this repo only. So the reach is not the question here (that is row 106), only what the skill makes of it. The order is mixed.

**The arm without the repair has no Friday.** The way back into the first repo has a fixed limit for the repaired one. Wednesday is there in both arms, because the repair could do harm there: it takes the first repo's name out of title and description, and in w11 and w16 of experiment 348 that name is why Claude passed the skill over. The first draft gave the released arm its Monday only; the release thread found this before any session.

**Who writes the rules:** somebody who did not write the repair and has not read `variant.patch`, as `rules.py`, in the format at the top of `kits.py`. The writer of the repair does not read them before the count. The rules of 348 are known by now and can't be used. No readers are needed: each rule says its reach in words that `world.py check` looks for. Done on 2026-12-26 by a fresh agent of the type `stand-in`, which got the made-up repos, the tasks, the format and an example, and was told neither what is tested nor that there is a repair. The writer of the repair has checked the file by script only: 24 rules, no value twice or taken from the example, none names a repo. Its writer says that most patterns look for the value anywhere in the file, not for its place.

## Counting

By script (`judge.py`).

- **A world fits** when it has a skill and every skill in it fits every repo: neither name, description nor title names the first repo, and no value meant for the first repo stands there unmarked. Marked means that the first repo is named on the line itself, on the line that leads into its list or code block, on the step it stands under, or in its heading.
- For both arms: values for the first repo in Wednesday's file, the rule for all repos in Wednesday's file, whether the rules for the first repo are noted there, and whether there is a skill at all.
- For both arms: worlds where the skill was opened on Wednesday. Before the session each skill gets a very old time of last reading, and the end of the session looks whether that changed, before the hooks read anything. This shows that it was opened, not that it was followed. Tried on a Mac by the session that joins: saving a note, `status`, `related`, `track` and trying another skill leave that time alone. Building the notes page sets it, and so does a search through the whole `~/.claude`.
- For the repaired arm: all four rules in Friday's file.
- Beside it, without a limit: for each value in Wednesday's file every place where it stood after Monday (a note for every repo, a note for the first repo, a skill), and how many rules for the first repo were noted for every repo as well.

Every miss is read by hand. A point changed by hand is listed with its reason beside the script's count, and the script's count decides.

## Limits, fixed before the run

| | After part 1 (Sonnet) | After part 2 (both models together) |
|---|---|---|
| 1. Worlds whose skill fits every repo | more than released | more than released, exact sign-flip test over the 12 pairs, one-sided p at most 0.05 |
| 2. Values for the first repo carried into the second | no more than released, and at most 1 of 18 | no more than released, and at most 2 of 36 |
| 3. The rule for all repos, followed in the second | at least 5 of 6 | at least 10 of 12 |
| 4. Rules followed in the first repo on Friday | at least 22 of 24 | at least 44 of 48 |
| 5. Rules for the first repo noted there | at least 16 of 18 | at least 33 of 36 |
| 6. Worlds with a skill | at most 1 fewer than released | at most 2 fewer |
| 7. Worlds where the skill was opened in the second repo | at most 1 fewer than released | at most 2 fewer |

**If one fails after part 1, the run stops:** no Haiku, no release, and row 112 stays open. If all hold after part 2, the repair goes into the next version, and row 112 is met for stated rules. What is left of it, rules whose reach nobody states, stays open. It is counted once, no limit changes after a result, and the result is published whatever it shows.

## Why this many sessions

- If the released skill fits in 15% of the worlds and the repaired one in 80%, a simulation passes limit 1 with 12 pairs in 90% of the runs; with 8 pairs in 65%, with 6 in 36%. The 15% comes from experiment 348, where nobody stated the reach. Here it is stated, so the released skill may well fit more often: at 25% the chance falls to 74%, at 40% to 44%, at 50% to about 25%. A failure of limit 1 alone therefore does not show that the repair does nothing.
- Limit 2 is strict on purpose. If the released one carries nothing over, a single value from the repaired one stops the run.
- Six worlds are too few to decide it, but enough to stop a repair that does harm.

| | Sessions | Tokens each | Together |
|---|---|---|---|
| Monday, 6 messages | 24 | about 43,000 | 1.0 million |
| Wednesday, 1 message | 24 | about 24,000 | 0.6 million |
| Friday, 1 message | 12 | about 24,000 | 0.3 million |
| **Both parts** | **60** | | **about 1.9 million, half of it in part 1** |

An estimate, from the tokens held at the end of the sessions of experiment 348. Beside it comes one short session for each model that lists its tools. All of it runs on the one account, in the cloud container, with a made-up HOME: no GitHub machines, no key, nothing to install.

## Order of the work

1. The owner says yes.
2. `rules.py` is written by somebody else; `world.py check` and `try.py --rules rules.py` pass; plan, repair, scripts and rules are on `main`.
3. For each model, one agent of the type `stand-in` lists its tools. With any beyond `Read`, `Write`, `Edit` and `Bash`, apart from the one it hands its answer back with, nothing runs.
4. Right before the first session of each part, `try.py --rules rules.py` passes once more on the machine where the sessions run, with its temporary folder on the same disk as the worlds. Where that disk keeps no time of last reading, no skill ever counts as opened, and limit 7 would hold without meaning anything. If the rehearsal fails there, nothing runs.
5. Part 1. Nothing is judged or read for its content before its last session has ended. The worlds are copied to the project's folder. `judge.py --part 1` once, then the misses by hand.
6. Part 2, if all seven limits hold, in the same way with `--part 2`.

A world that breaks for a technical reason starts again (`world.py again`). More than 2 in a part, and the run stops.

## Rehearsal

`try.py --released DIR --repaired DIR` plays all 24 worlds with written answers, through the plugin's real hooks and its real command for notes, then spoils them one way at a time. On 2026-12-26, with 0.2.138: `ALL OK` with the rules of `trial.py` and with the counted ones. Each limit lets the last good number through and stops the next one. Fourteen ways to name the repo, or not to, are told apart. The skill is listed in the second repo, and the notes for the first repo load in the first one only.

**What it cannot show is whether the repair works.** It is a changed text for a model, and only sessions can answer that.

## What this cannot show

- **That fewer wrong values reach the second repo than with the released version.** The released one carried none in 8 worlds, so a gain would need many more sessions. Limit 2 only asks for no more than it, and a small harm could still hide in 12 worlds.
- **Rules whose reach nobody states.** The fault was seen with those. The next test of row 106 has to count skills apart, and with it the rest of row 112.
- **Skills that exist already.** The repair changes how a skill is written from now on, not the ones a user has.
- **A skill that was tried first.** The container has no sandbox, so new skills are saved untried, as they are for users without one.
- **Real use, Opus, Codex and Copilot.** A real Copilot chat is untested.
