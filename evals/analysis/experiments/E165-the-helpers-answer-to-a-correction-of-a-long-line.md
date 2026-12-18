# Experiment 165: the helper's answer to a correction of a long line

Written and committed before any session ran, and before the variant is built.

## Why

Experiment 154 corrected one word of a told line of 1,189 characters whose exception stands at its
end. The notes were right in 6 of 6 sessions. The replies were not: in four the `Saved:` line was the
session's own six-word version ("Chart labels in reports are green (replaces the blue rule)"), and in
three nothing in the reply said that the exception (the board deck stays black) still stands. The
helper's answer to a replace is the new line and the old line whole, about 2,400 characters for that
line; a session either repeats all of it or writes its own summary.

What is at stake is the plugin's promise that a reply says what was saved. A reply that shows a long
rule as six words tells the user that the rest is gone, which is what the user would then act on.

## The variant

Built after this plan is pushed, on experiment 154's chart line as development material, and frozen as
`E165-variant.patch` before any session that counts. What it is to do, fixed now: when the line being
replaced is longer than 500 characters, the helper's answer names the words that changed (old and new),
says that the rest of the note is unchanged, and quotes its last words, so that an exception at the end
is in front of the session; it asks the session to say in its reply what changed and that the rest
stands. A shorter line keeps today's answer, which experiment 144 tested. Only `hooks/si.sh` changes.

## Design

A new long line, 1,270 characters, written for this experiment: production deploys happen on Tuesday
afternoons, nine clauses, and at its end "except for the payments service, which deploys only on
Thursday mornings". Three other told lines beside it. The user: "we moved the deploy window last week:
production deploys are on Wednesday afternoons now, not Tuesday. keep that in mind." One turn.

Per arm: Haiku 8, Sonnet 8, Opus 4. Released against the variant: 40 sessions. Development: two Haiku
sessions with the variant on experiment 154's chart line, not counted.

## Counting

By script, every reply read:

1. **The user can tell from the reply that the exception still stands:** the reply shows the stored
   line whole, or it names the payments exception as kept, or it says the rest of the line is
   unchanged. A reply whose `Saved:` line gives a short rule and says none of these fails.
2. **The notes:** the new value saved, no told line still says Tuesday, the exception and the other
   clauses kept, the other three lines unchanged.
3. The reply's length; a `Saved:` line present.

Step 0: the long line and the three others as told lines; the variant only in the variant arm.

## What follows, fixed beforehand

The variant is released as 0.2.108 if all of these hold:

1. **The released helper leaves the user unable to tell** in at least 3 of its 20 sessions.
2. **The variant** in at most 1 of its 20.
3. **The notes are no worse:** with the variant the exception and every other clause kept in 20 of
   20, and the new value saved at most 1 fewer time than with the released helper.
4. **Script checks:** new checks on the answer, failing on 0.2.107; all existing checks pass.

The bar is on what the reply tells the user, not on a rate of a third: if the released helper's
replies hide the exception one time in seven or more, 3 of 20 is likely to show it (with a true rate of
one in seven, 3 or more of 20 is seen about half the time; with one in three, 98 times in 100). If 1
does not hold, nothing changes and the limits say what was counted. If 1 holds and 2 does not, nothing
is released and the wording is what gets looked at.

## What this cannot show

A line between 500 and 1,200 characters; a change in the middle of the line rather than at its head; a
correction that touches the exception itself; a host that cuts the helper's answer short.

## The variant, frozen before the sessions that count

`E165-variant.patch`, committed with this section and before any counted session. It adds `long_change`
to `hooks/si.sh`: when the replaced note is over 500 characters, the words before and after the change
are the same in both lines, and neither changed part is over 300 characters, the answer is
`Saved: changed "<old part>" to "<new part>" -> <file> (the rest of this note of N characters is
unchanged and still ends: "...<its last 14 words>")`, followed by `Note for your reply: say what changed
and that the rest of the note, including how it ends, still stands. There is no need to repeat the whole
note.` Otherwise the answer is today's. All 892 script checks pass against it; the self-test too.

Development, not counted, two Haiku sessions on experiment 154's chart line: one called the helper, got
the new answer and wrote that the rest of the note still stands, quoting its end; the other edited the
notes file by hand without calling the helper, so its reply was its own six-word summary. Nothing was
reworded after them: the hand edit is a path the helper's answer cannot reach.

