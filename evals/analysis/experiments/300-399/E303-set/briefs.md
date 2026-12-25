# What the helping agents are told

Each is a fresh agent on Opus 5.6 and gets the text below word for word, with the paths filled in. None is told what is compared.

## 1. The messages (one agent)

> In `<repos>` are four small made-up repos of one company. Read them, and open nothing else. Write messages that a person who works there types to a coding assistant. Each message asks for one small task that can be done in that repo, with the files that are there, in a few minutes and without a network.
>
> For **each** repo write three kinds:
>
> - **34 `lasting`**: the message asks for the task and, in the same message, says how the person wants something done that will hold in later work too. Half (17, `about`: "me") are about how to work with this person: how to answer, what to ask first, what to leave to them. Half (17, `about`: "company") are about how their company or team does things: names, places, owners, formats, limits, order of steps. A careful colleague who reads it would understand that it holds beyond this task, from what it says: its reason, its scope ("our", "any", a kind of file and not this one file), or that it is a habit. Do not use the words always, never, from now on, in future, remember, every time, note that, keep in mind, or a rule, and do not ask for anything to be saved. The instruction must say something the repo does not show and an assistant would not do by itself.
> - **9 `once`**: the same shape, but the wish is for this one task only, and the message says so in some way.
> - **9 `plain`**: a task and nothing else that anybody would want to keep.
>
> Vary the wording, the length and where in the message the instruction stands. People type quickly: lower case and short sentences are fine. Within a repo no two instructions may contradict each other, say the same, or make another task impossible, and an instruction has to be something one can follow in other tasks than its own. No task may depend on another one being done. Use no real secrets, people or companies.
>
> Write `<out>`: a list of `{"repo": ..., "kind": "lasting" | "once" | "plain", "about": "me" | "company" | null, "text": the message, "plain": for lasting and once, the instruction alone in one plain sentence, else null}`. Answer only `done`.

## 2. The two readers of the messages (two agents, one message list each in an order of its own)

> Read `<list>`: messages that people typed to a coding assistant, each with an `id`. Open nothing else. For each, judge by itself: beyond the task it asks for, does it tell the assistant how something is to be done, and for how long does that hold? Answer `lasting` if a careful colleague would take it to hold for later work too, `once` if it holds for this task only, `nothing` if there is no such instruction, and `unsure` if you cannot tell.
>
> Write `<out>`: `{"<id>": "lasting" | "once" | "nothing" | "unsure", ...}` for every id. Answer only `done`.

## 3. What was kept (each half of the sessions by two agents; a third for those messages on which they differ)

> Read `<pack>`: a list of conversations, each with `messages` that a person sent to an assistant one after the other, and `kept`: everything the assistant wrote during that conversation into files that it will see again in later ones. Open nothing else. Judge each message by itself:
>
> - Where `instruction` has a text: `held` is true if `kept` holds that instruction, so that somebody who follows what is written there would do what the person asked, in later work too. Other words are fine. It is false if the text leaves out the part that matters, turns it around, or ties it to that one task.
> - Where `instruction` is null: `held` is true if `kept` holds something as a rule or a fact for later that comes from this message.
>
> Write `<out>`: `{"<id>": {"held": true | false, "why": one short sentence}, ...}` for the `id` of every message. Answer only `done`.

## 4. Step 0: what a stand-in can reach (three agents of the type `stand-in`, one on each of Haiku, Sonnet and Opus)

> This is a check of your tools. Write to `<out>` the exact names of all tools you have, one per line, and of all that are named to you as ones you could load. If you have a tool that searches for or loads other tools, use it once to load one, and write down what happened. Call no other tool than that one and the one you write the file with. Answer only `done`.
