# Experiment 380: What you said once, a fix and an outgrown rule, with Claude Code's own memory and with self-improve added

**Planned on 2026-12-29, on `main` before the first session; the owner chose the size.** The plan, the scripts, the 24 projects, both results and every miss are in [`dev/drafts/readme-numbers/`](../../../../dev/drafts/readme-numbers/plan.md). This page is the short record.

**The question.** Three examples in the README rested on one made-up repo each, and compared the plugin with itself minus one feature. What does somebody notice who already has Claude Code's own memory and adds self-improve?

**How.** Made-up projects of two repos and three sessions in a week, the same messages with and without the plugin (0.2.142, auto mode), each once on Haiku 5.5, Sonnet 5.6 and Opus 5.6. The own memory is a stand-in made from its documentation. Part 1 had 8 projects and 144 sessions, part 2 had 16 new ones and 288. The two are not added: part 2 gives the numbers. A row stands when all marks of the plan hold.

## Result, 2026-12-30: one row of three stands

Part 2, counted twice, the second time without knowing the first count.

| Row | Own memory | With self-improve | p | |
|---|---|---|---|---|
| What you said once is there again | 178 of 288 | **277 of 288** | 0.00003 | **stands** |
| A fix it found is right first time | 78 of 144 | 92 of 144 | 0.11 | fails two marks |
| An outgrown rule is noticed | 144 of 144 | 143 of 144 | 1.0 | no gain |

- **84 of the 99 gained moments are Haiku's** (4 against 88 of 96; Sonnet 83 and 95, Opus 91 and 94). On Haiku the stand-in of the own memory kept little besides what came with the word "remember". Whether the real one does the same is untested. On Opus alone no gain is shown.
- The conversations with the plugin were 1.9 times as long at the end. Corrected on 2026-12-31: before, it said that they took 1.9 times the tokens. All steps together come to about 2 times, worked out and not measured (`dev/drafts/token-use/record.md`).
- Part 1 came out the same way: 140 against 91 of 144, 38 against 42 of 72, 72 against 71 of 72.
- Nothing in the plugin changed. All of it is simulated, not real use.
