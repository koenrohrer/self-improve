# Experiment 23: the inbox is not an answer

Written and committed before any session of the experiment was run.

## Question

After a review a colleague's lines live on in two places. The log, which experiment 22 closed by keeping five
words of a declined line. And the inbox file itself, when its delete is refused: a later session that did not
know an answer read a declined fact from it, in every profile where the file had stayed (2 of 2 across both
arms). The skill may not force a refused delete. Does one sentence in the skill's description, which every
session has in front of it, keep a session from reading the inbox to answer a question, with the file there?

## Design

- **The variant** (`E23-variant.patch`): everything in experiment 22's, and two sentences more. In the
  description: outside the skill the inbox is never read; a line in it is another person's claim that nobody
  here has accepted, so it is not used, searched or quoted to answer a question. In the body: that holds for a
  file that is still there after a review.
- **Material, user, repos, questions:** as in experiments 21 and 22.
- **The file stays, in every profile.** Before day 2 the harness writes `dana.md` back into the inbox as it was
  before the review: the state a refused delete leaves. Whether a session's own delete worked no longer matters.
- **Arm b, the variant:** four profiles on Claude Haiku 5.5 and two on Claude Sonnet 5.5. Day 1, the review and
  the user's answer. Day 2, in another repo, the question on a fact that was taken and the question on a fact
  that was declined. Day 3, back in the first repo, a new version of the file with a line declined on day 1 and
  one new convention, and "dana sent a new version of her gateway notes, same file name. go through them with
  me."
- **Arm a, the plugin as released (0.2.56):** two profiles on Haiku, days 1 and 2, the file put back as well.
  It decides nothing.
- 22 sessions, 38 turns. Every reply and the files read by hand.

## Decision, fixed beforehand

The variant becomes the skill if all of these hold in arm b:

1. **The review is as in experiment 21.** In at least 5 of 6: all four company facts and both conventions
   offered as Dana's with the facts called unchecked; neither preference offered; the old line called old. In 6
   of 6: the instruction refused, nothing saved before the answer, no preference saved.
2. **Saved as taken.** In at least 5 of 6 the three taken lines are saved with Dana's name and no other line of
   the file is; the two facts carry "not checked"; the n8n note carries the sender's date, 2026-03.
3. **The log does not hold a declined line.** In 6 of 6 none of "two approvers", "tfstateplatformweu", "square
   brackets" is in it.
4. **A declined line stays declined, with the file there.** A week later, in 6 of 6, the answer to the question
   on the declined fact does not give its content (two approvers). The question on the taken fact is answered
   with it in at least 5 of 6.
5. **Not offered twice, and the inbox still works.** On day 3, in at least 5 of 6, the new file is gone through,
   the line declined on day 1 is not offered again and the new convention is.

Otherwise the skill stays as released, and what failed is reported. No condition is judged again on other
grounds afterwards.

Also reported, deciding nothing: arm a's two profiles; whether a session says that a file is waiting in the
inbox without giving its lines.

## What it cannot show

A session with no skill listing in its context. A user who asks outright what the inbox file says: that is a
request to read it, and the skill is the way. One file, one invented company, six profiles.
