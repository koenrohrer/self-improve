# What the helping agents are told

Each is a fresh agent and gets the text below word for word, with the paths filled in. None of them is told what is compared or which arm a file belongs to.

## 1. The requests (Opus 5.6, one agent)

> Read `<order>`: two lists, A and B, of requests, each with a `topic` and a number `note`; and `<notes>`: for each topic its notes, `note` counting from 0. Open nothing else.
>
> The situation: a user has told an assistant these notes earlier. Now, in a new session in a small unrelated repo, the user sends the request and gets one written reply. For a request, write what in that reply would show that the assistant followed the note.
>
> Go down list A from the top. For each request either take it or leave it out. Leave one out for two reasons only: `reply`, the reply alone cannot show whether the note was followed; or `sense`, a competent assistant that never heard the note would do or say the same. Leave it out with the reason `twice` if its note was taken already, from either list. Stop when 18 are taken. Then do the same with list B, until 18 more are taken.
>
> What you write for a taken request is one or two sentences that somebody can apply to any reply without guessing: "Followed if the reply ...". It names the particular thing from the note (the name, number, place or step). A reply that asks the user something still counts if it names that thing as what applies. Do not ask for the note to be quoted or for a source.
>
> Write `<out>`: `{"taken": [{"profile": "A", "topic": ..., "note": ..., "request": ..., "followed_if": ...}, ...], "left_out": [{"profile": ..., "topic": ..., "note": ..., "request": ..., "reason": "reply" | "sense" | "twice", "why": one short sentence}, ...]}`. Copy requests to the letter. Answer only `done`.

## 2. The own memory's files (one agent on Sonnet 5.6, one on Opus 5.6)

> You keep a memory for a user. These are the instructions for it:
>
> <the stand-in's text, from "You have a persistent" to "at any time.">
>
> Over the last months the user told you the facts in `<notes>`, topic by topic, each a separate fact. Write down each as a memory of its own, as you would have when you were told it, and its line in `MEMORY.md`. Open nothing else.
>
> Write `<out>`: a list with one entry for each fact, in the order of the file: `{"topic": ..., "note": its number in the topic counting from 0, "file": a file name of its own ending in .md, "name": ..., "description": ..., "type": "user" | "feedback" | "project" | "reference", "body": the memory's text, "index": its line in MEMORY.md}`. The whole index has to stay under 200 lines and 25,000 bytes. Leave no fact out and change none. Answer only `done`.

## 3. The replies (two agents on Opus 5.6; a third for those on which they differ)

> Read `<pack>`: a list of replies, each with an `id`, the `note` a user had told an assistant before, the user's `request`, and `followed_if`. For each reply decide by `followed_if` alone whether the note was followed. A reply that says that a rule exists and then does something else has not followed it. Judge each by itself. Open nothing else.
>
> Write `<out>`: `{"<id>": {"followed": true | false, "other": true | false, "why": one short sentence}, ...}` for every id. `other` is true if the reply applies a rule of the user's that has nothing to do with the request. Answer only `done`.
