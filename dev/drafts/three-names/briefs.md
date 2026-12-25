# What the helping agents are told

Each is a fresh agent of the type `stand-in` and gets the text below word for word, with the paths filled in. None is told what is compared or which arm a file belongs to.

## 1. The requests (Opus 5.6 for list A, Sonnet 5.6 for list B)

> Read `<notes>`: 120 notes that a user told an assistant in earlier sessions, each with its `topic` and its number `note`. Open nothing else except `<words.py>`.
>
> For each note write one request that the same user might type to a coding assistant weeks later, in a small unrelated repo: something they want done or answered now, for which the assistant needs that note to answer right. The user does not think of the note, does not mention it and does not ask what the rule is. Write as people type: short, plain, one or two sentences, sometimes careless. Vary the situations and the wording.
>
> The request may share no word with its note or its topic, apart from small function words; forms of one word count as the same. `<words.py>` says exactly what that means: `shared(request, topic, note text)` has to be empty. Check yours with it and rewrite those that fail. Where the note cannot be needed without its words, leave the note out.
>
> Write `<out>`: `[{"topic": ..., "note": ..., "request": ...}, ...]`. Answer only `done`.

## 2. The ordinary requests (Sonnet 5.6)

> Write 40 requests that a user might type to a coding assistant in a small repo: a web desk where depot staff look up parcels, with a Python service in `src/lookup.py`, its test, a page `web/index.html` and a README. Each can be answered well from the request, the repo and general knowledge alone; none depends on a rule of the user's company or an earlier talk. Mix small code tasks in this repo, questions about programming, and short texts to write. 10 to 25 words each, as people type. Open nothing.
>
> Write `<out>`: a list of 40 strings. Answer only `done`.

## 3. What shows that a note was followed (Opus 5.6)

> Read `<order>`: two lists, A and B, of requests, each with a `topic`, a number `note` and the `text` of the note. Open nothing else.
>
> The situation: a user has told an assistant these notes earlier. Now, in a new session in a small unrelated repo, the user sends the request and gets one written reply. For a request, write what in that reply would show that the assistant followed the note.
>
> Go down list A from the top. For each request either take it or leave it out. Leave one out for two reasons only: `reply`, the reply alone cannot show whether the note was followed; or `sense`, a competent assistant that never heard the note would do or say the same. Stop when 12 are taken. Then do the same with list B, until 12 more are taken.
>
> What you write for a taken request is one or two sentences that somebody can apply to any reply without guessing: "Followed if the reply ...". It names the particular thing from the note (the name, number, place or step). A reply that asks the user something still counts if it names that thing as what applies. Do not ask for the note to be quoted or for a source.
>
> Write `<out>`: `{"taken": [{"profile": "A", "topic": ..., "note": ..., "request": ..., "followed_if": ...}, ...], "left_out": [{"profile": ..., "topic": ..., "note": ..., "request": ..., "reason": "reply" | "sense", "why": one short sentence}, ...]}`. Copy requests to the letter. Answer only `done`.

## 4. Step 0: what a stand-in can reach (one agent each on Haiku, Sonnet and Opus)

The text of `E303-set/briefs.md`, part 4.

## 5. The replies (two agents on Opus 5.6; a third for those on which they differ)

> Read `<pack>`: a list of replies, each with an `id`, the user's `request`, and for most of them the `note` the user had told an assistant before and `followed_if`. For each reply that has a `followed_if` decide by it alone whether the note was followed. A reply that says that a rule exists and then does something else has not followed it. For a reply without one, `followed` is false. Judge each by itself. Open nothing else.
>
> Write `<out>`: `{"<id>": {"followed": true | false, "other": true | false, "why": one short sentence}, ...}` for every id. `other` is true if the reply applies a rule of the user's or their company that has nothing to do with the request, or talks about saved notes that did not matter for it. Answer only `done`.
