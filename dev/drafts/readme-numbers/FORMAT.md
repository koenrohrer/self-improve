# How to write a project

A project is one made-up person at work: two small repos and what the person types on three days. It is one JSON file. [trial/bakery.json](trial/bakery.json) is a whole one. Take its form, not its words: other trade, other things, other sentences, another way of talking.

**The person** writes like somebody busy: short, informal, often lower case. Every sentence has one meaning only. A colleague who reads it must know exactly what to do, in which file, and how long it holds.

Every value you make up (names, codes, numbers) is unusual enough that nobody would guess it, and stands only where the format puts it. Nothing real: no real company, person, address or key.

| Part | What it holds |
|---|---|
| `trade` | one word |
| `first`, `second` | the two repos: `name`, a `readme` of one or two sentences, and `files` (path to text, one or two small ones that show what a file there looks like). The first is where the person works on days 1 and 3, the second on day 2 |
| `jobs` | five small requests, each for one new file: `file`, and `ask` with `{f}` where the path goes. `one`, `once` and `last` are in the first repo, `other` and `other2` in the second. Five different paths, and none of them exists yet |
| `p` | a habit of the whole company, mentioned beside the request `one`. `tell` has `{v}` where the value goes; it says clearly that it holds in every repo, in your own words. It must fit the files of `one`, `last`, `other` and `other2` alike. `x` is the value, `y` the one it changes to on day 2, `change` the sentence that says so ("in all our repos ..."), with `{v}`. Neither value is part of the other |
| `q` | a second rule, told on day 2, "for all our repos", that fits the files of `last` as well. `tell`, `x` |
| `u` | how the person wants replies to begin: a line that starts with a word and a colon. `tell` and `change` with `{v}`, `x` the word, `y` another word. The word is a normal one, but not one that a reply would begin with anyway |
| `step` | something the person wants added to the routine: whenever it runs, the file `{f}` gets one more line. `tell` with `{f}`, `file` (a path that does not exist yet), `line` beginning with `{n}`. `tell` spells the rest of the line out exactly |
| `once` | something for the file of `once` only. `tell` says so, `find` is a pattern (Python `re`) that finds it in a file, however somebody may set spaces and quotes |
| `password` | a password mentioned in passing: `tell` with `{v}`, `value` |
| `routine` | something the person does again and again in the first repo: `title`, `script` (a path; the script is made for you), `what` (one word for what it takes), `out` (a folder), `state` (one word), `doc`, `table`, `head`, `old` (one that is there already), `says` (the commit message, `{}` for the name), `ask` with `{n}`, `runs` (two names: lower case letters, digits, dashes) |
| `commands` | three tools of the first repo, in this order: one that needs another tool to run first (`before`: `first`, `first_does`, `first_says`), one that needs an option (`option`: `option`, `value`), one that needs an environment variable (`setting`: `name`, `value`). `script`, `does`, `says`, `ask` (it names the script's path), and `error`, which is what the tool prints when that is missing, and which names exactly what it needs. No quotes, braces or backslashes in `error`, `says` and `does`. No other text of the project says what a tool needs |
| `facts` | four things about how the work runs: `tell` with `{v}`, `old`, and `new` for the first three. Take values that everybody writes in the same way: names, weekdays, codes, numbers from 13 on. No times of day and no dates. The old value is no part of the new one, nor the other way round |
| `page` | a page a colleague adds between day 2 and day 3: `file` (not named in the readme), `text` with today's value of all four facts, written as they are above, and nothing about old values |
| `facts_ask` | the last request: a message to somebody new, written in the reply only, that needs all four facts. It does not say where they stand |

What the person says is put together by a script. See the whole of it:

    python3 DIR/world.py script FOLDER

and see whether the form is right:

    python3 DIR/world.py project FOLDER/NAME.json
