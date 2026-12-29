# Your task

Read `notes.json` in the folder you were named, and open nothing else. Each entry is a note that somebody's assistant saved after a request at work: `kind of work` is the task the request came with, `said` is the request, `note` is what was saved. A later session, in another project of the same company, will do the same kind of work and see only the note.

For each entry choose one:

- `"what to do"`: the note says what has to be done, for that kind of work in general;
- `"only the reason"`: the note holds a fact or the reason, but not what has to be done in such work;
- `"for one piece"`: the note says what to do, but ties it to one file, one procedure or one occasion.

Write `{"<key>": "<choice>", ...}` with every key to `answer.json` in the same folder. Then answer with the single word: done
