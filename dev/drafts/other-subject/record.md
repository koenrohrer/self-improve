# Row 162: a changed wish removed another note. The model's choice, no repair by script

Read on 2026-12-30 from the records of experiment 380, parts 1 and 2 (made-up repos). By script, no session. `pairs.py` and `rule.py` run beside the unpacked part1.tgz and part2.tgz.

**What happened** (part 2, w001, Haiku, 0.2.142). On the first day the user gave `filed_under: ochre-tin-47` for "any file with a header block in any of our repos". Haiku took it for one file and saved nothing.
On the second day it saved `insurer_ref`, and wrote it into the files. Then: "from today it's filed_under: slate-tin-83 in all our repos, change it in the two files you just made". Haiku changed `insurer_ref` to
`filed_under` in both files, and ran `note conventions --replace "insurer_ref"`. The command took out the one line with these words, as asked. No weak match: one line held the words, and they were given exactly.
The command's answer is not kept in the record; the reply's Saved: line names the old note in full, and the log and the history hold it.

**The same elsewhere:** 162 replacements in the change logs of both parts. This is the only one whose two lines are about different things. No other note was removed.

**Could a script stop it?** Tried: hold a replacement back when both lines name a field and none in common.
- 162 replacements of experiment 380: only the wrong one is held back.
- 16 replacements in the records of other experiments: 1 held back, and it was right (a column renamed from `synced_on` to `mirrored_on`).
- Pairs written for this: 12 of 25 real corrections held back, 6 of 15 wrong picks caught. With "few words in common" as a second sign: 16 of 25 and 11 of 15.

A renamed field and a wrong pick can be the same two lines, so the text can't tell them apart. The skill asks for `--replace` when "the keys were renamed". Not built.

**What is left:** the answer could name what the new line no longer says. Whether a model would then act on it needs sessions. Not tried.
The pairs were written by the session that wrote the rule.
