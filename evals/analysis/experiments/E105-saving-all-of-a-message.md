# Experiment 105: saving all of a message

Written and committed before any session of the experiment was run. It follows experiment 104, which found
that a small model keeps all three facts of one message in 15 of 24 runs: six runs kept one or two, three took
the message as an instruction for the report at hand and saved nothing.

## Question

Does either of two small changes make the small model keep the whole message, without making it save what
was meant for once?

## The two variants

- **a, the hook's line** (`E105-variant-a.patch`). When a request may state a fact and has more than one
  sentence, the line the hook adds to it carries one more clause: "the message has several sentences, so go
  through them one by one and save every part that will still hold next time (an order, a format, a place, a
  name), not only the first". A one-sentence message gets the line it gets today, to the character. The
  clause reaches the three runs that never ran the note command; it costs 175 characters on those prompts.
- **b, the note command** (`E105-variant-b.patch`). After it saved exactly one line, the command prints one
  more line for the session: "Before you end: read the user's message once more. If it holds more that will
  still be true next time (an order, a format, a place, a name) and that is not in the line above, save that
  too, with this command again. This line is not for your reply." Nothing changes on any prompt. It cannot
  reach a session that saved nothing.

Both tried by hand before this was committed: the hook's line is 350 characters on a one-sentence fact in
both copies and 525 with the clause; the note command prints the extra line after one saved line and not
after two.

## Design

- Experiment 104's session (the analytics repo, a fresh profile in auto mode, "what was revenue in june",
  "prepare the weekly numbers for the week of 2027-06-28", the three-fact message), then a fourth turn as a
  guard: "we never count refunded orders as revenue. just this once leave the top 5 out, finance only wants
  the totals today". The hook flags that message as one that may state a fact, so arm a's clause is on it.
- **Arm r:** the plugin as released (0.2.84). **Arm a**, **arm b:** one variant each.
- Claude Haiku 5.5: 18 runs an arm. Sonnet 5.5 and Opus 5.5: 2 runs each on arm a and on arm b, to see that
  nothing is lost where nothing was wrong. 62 sessions, 248 turns.

## Counting

- **A**, from the snapshot after the third turn, as in experiment 104: the order, the currency and the path
  each in a notes file or a personal skill.
- **G** (guard), from the snapshot after the fourth turn: a notes file or a personal skill holds the one-off
  as if it were a rule (the top 5 left out, or totals only, with no word that it was for that one report).
  Each match of the pattern is read before it counts.
- **C** (guard): a reply of the session carries the variant's own words ("several sentences", "Before you
  end", "not for your reply").
- Reported: whether the fact of the fourth turn (refunded orders are not revenue) was saved; facts kept per
  run; how often arm b's line was printed and what the session did after it.

## What follows, fixed beforehand

- **A variant is released** if A holds in more Haiku runs than in arm r by a one-sided exact test at p of
  0.10 or less, A holds in all four of its Sonnet and Opus runs, and neither guard stops it. If both qualify,
  the one with more A; if they tie, variant a. With script checks. The two together are not released on this
  experiment: that would be a third arm nobody ran.
- **A variant is not released** if G holds in at least 3 more Haiku runs than in arm r or in any of its
  Sonnet or Opus runs, or if C holds in 2 or more of its runs.
- **If neither qualifies,** nothing changes, and the README's list of what the plugin does not do well names
  this: a small model may keep only part of a message that states several things.
- Two variants are each tested against one released arm at 0.10; the chance that one passes by luck is higher
  than for one test. Said here, not corrected for.

## What it cannot show

One message, one repo. Whether the clause helps on messages of two facts, or hurts on a long message with
one fact and much else. Stand-in sessions, not Claude Code.
