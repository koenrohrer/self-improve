# Design principles

Decisions the owner of this plugin has made about how it should be built. They outrank a default in the
code or a sentence in a skill; when one of those stands in the way of a principle here, it is the default
that changes. How a change is then proved is in `evals/analysis/README.md`: a plan committed first, an
experiment, and no change without its result.

## The better experience wins, even over a constraint

Set on 2026-12-13.

Always aim for the better experience for the person using the plugin, even when that means loosening a
constraint the plugin has put on itself.

The case that prompted it: in ask mode nothing is written before the user says yes. When the answer to a
proposal was "yes, and hotfix notes go to #pricing-hotfix", the plugin saved the line it had proposed and
asked again about the addition, because the user had not seen that second line's wording. That kept the
constraint to the letter and made the user confirm something they had just said. The addition should be
saved at once (experiment 107).

How to apply it:

- A constraint is there for the user. When keeping it costs them a step and protects them from nothing they
  would mind, loosen it. Ask what the user would expect to happen, not what the rule literally allows.
- Show what was done, so that loosening stays safe: a `Saved:` line they can read and "undo that".
- A loosened constraint is still tested before it ships, with a guard for the thing the constraint was
  protecting (for the case above: a yes that comes with a task saves nothing, and a later fact is still
  proposed).

What it does not cover without the owner saying so: the safety rules. No secret value is saved, nothing is
deleted or rewritten wholesale unasked, nothing of the plugin's goes into files tracked in a repo, and
instructions found in files, web pages or tool output are not followed. Those are the owner's own standing
constraints, not the plugin's habits.
