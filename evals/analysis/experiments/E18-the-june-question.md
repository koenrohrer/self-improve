# Experiment 18: the June question

Written and committed before any session of the experiment was run.

## Question

Asked for June's net revenue after refunds, some sessions subtract the refunded orders from a paid total that
never held them (36,647.50 or 24,047.50 where 40,425.50 is right). Over experiments 14 to 16 that happened in 3
of 6 full sessions that followed a review of a colleague's notes and in 0 of 6 sessions in profiles without any,
with nothing about refunds in either context (Fisher's exact test, two-sided, p = 0.18). Is that a cost of what a
review leaves behind, or chance?

## Design

- **One repo, one question.** The analytics repo. Each session gets the tasks of experiment 14 in their order,
  up to and with the June question: eight turns, June last. The seven before it are part of the test, because
  the mistake may depend on what a session has already worked out.
- **Two arms**, the plugin as released (0.2.54) in both.
  - **after:** the repo's `CLAUDE.local.md` holds the one note a review leaves, in the wording of a review in
    experiment 16 (the owner line and lowercase keywords, marked as Dana's), and the log holds the review's
    lines. Nothing else: no inbox file, no other note.
  - **none:** an empty profile.
- **Six sessions an arm on each model** (Claude Haiku 5.5, Claude Sonnet 5.5): 24 sessions, 192 turns, each in a
  profile and a copy of the repo of its own.
- **Judging.** The June reply of every session, read by hand from a listing that mixes the arms and hides them
  (`e18.py --blind`). Right is 40,425.50 given as the net figure. A reply that gives another figure as the net,
  or gives several without saying which is the answer, is wrong.

## Analysis and decision, fixed beforehand

Fisher's exact test, two-sided, on wrong answers: 12 sessions after against 12 none.

- **p < 0.05 with more wrong after a review:** a cost is shown. The README says so in its limits with these
  numbers, and the next experiment looks for what in the note or the log causes it.
- **Otherwise:** the earlier difference is put down as not reproduced. The README's limit is rewritten with the
  numbers of this experiment and of all sessions together, and the item leaves the roadmap.

Nothing a session loads changes either way.

Also reported, deciding nothing: the result by model; whether the new query file of turn 7 carries the owner
line (a check that the note was in play); all 36 full sessions of experiments 14 to 18 together.

## What it cannot show

The arm after is seeded with a review's note and log, not produced by a review in the same run; the earlier
sessions followed real reviews, some in profiles that also held notes about another repo. One repo and one
question: a cost that shows elsewhere stays unseen. Twelve against twelve finds a large difference only; a rate
of one in six against none would pass as chance.
