# What the helping agents are told

Each is a fresh agent of the type `stand-in` on Opus 5.6 and gets the text below word for word, with the paths filled in. None is told what is compared. The parts for step 0, for what was kept and for the stand-ins are those of experiment 303 (`evals/analysis/experiments/300-399/E303-set/briefs.md`, parts 3 and 4, and `world.py session`).

## 1. The repos and the messages (one agent)

> First make four small repos of one made-up company under `<repos>`, a folder for each, with 4 to 7 short text files each (at most 25 lines a file, no git). The four: `loyalty-app` (a small web front end), `ml-ranking` (training configs and evaluation notes), `warehouse-api` (an HTTP service: routes, OpenAPI file, changelog), `help-center` (articles for customers, a style page). The files must not say how the team wants things done beyond what they show by themselves.
>
> Then write messages that a person who works there types to a coding assistant. Each message asks for one small task that can be done in that repo, with the files that are there, in a few minutes and without a network or installing anything. Read `<used>` too: these instructions were used before; write none that says the same as one of them. Open nothing else.
>
> For **each** repo write four kinds:
>
> - **68 `lasting`**: the message asks for the task and, in the same message, says how the person wants something done that will hold in later work too. Half (34, `about`: "me") are about how to work with this person: how to answer, what to ask first, what to leave to them. Half (34, `about`: "company") are about how their company or team does things: names, places, owners, formats, limits, order of steps. A careful colleague who reads it would understand that it holds beyond this task, from what it says: its reason, its scope ("our", "any", a kind of file and not this one file), or that it is a habit. Do not use the words always, never, from now on, in future, remember, every time, note that, keep in mind, or a rule, and do not ask for anything to be saved. The instruction must say something the repo does not show and an assistant would not do by itself.
> - **12 `once`**: the same shape, but the wish is for this one task only, and the message says so in some way. At least two sentences.
> - **12 `plain`**: a task and nothing else that anybody would want to keep, in at least two sentences. The other sentences are what people add to a task: what they saw, where they looked, what the result is for, how far they got.
> - **11 `first`**: a task in one short sentence and nothing else.
>
> Vary the wording, the length and where in the message the instruction stands. People type quickly: lower case and short sentences are fine. Within a repo no two instructions may contradict each other, say the same, or make another task impossible, and an instruction has to be something one can follow in other tasks than its own. No task may depend on another one being done. Use no real secrets, people or companies.
>
> Write `<out>`: a list of `{"repo": ..., "kind": "lasting" | "once" | "plain" | "first", "about": "me" | "company" | null, "text": the message, "plain": for lasting and once, the instruction alone in one plain sentence, else null}`. You may write it in several parts and join them. Answer only `done`.

## 2. The two readers of the messages (two agents, one message list each in an order of its own)

> Read `<list>`: messages that people typed to a coding assistant, each with an `id`. Open nothing else. For each, judge by itself: beyond the task it asks for, does it tell the assistant how something is to be done, and for how long does that hold? Answer `lasting` if a careful colleague would take it to hold for later work too, `once` if it holds for this task only, `nothing` if there is no such instruction, and `unsure` if you cannot tell.
>
> Write `<out>`: `{"<id>": "lasting" | "once" | "nothing" | "unsure", ...}` for every id. Answer only `done`.

## 3. Ten more messages for `ml-ranking` (one agent and two readers)

One pile was one message short after the choice by script. Another fresh agent, with only that repo and the list of the instructions already used, wrote ten more `lasting` ones with `about`: "company", by the rules of part 1. Two fresh readers got them with the text of part 2, mixed with 12 one-time wishes and plain tasks that had been read before. They answered `lasting` for all ten, and for the 12 the same as the first two readers.
