# Texts for the release. Experiment 340 passed, after 330 had failed

For a later version, not 0.2.138. `variant.patch` goes on top of that version's own change to the page (tried with `dev/drafts/slop-bugs/variant.patch`); `tests.patch` adds six checks to `dev/test_page.py`, so count the script checks again. The page is the same file on every system; Chrome alone was tried.

**Changelog.** The search on the notes page also finds a note when its words are typed in another order, apart from each other, or with another ending: "friday deploys" finds "No deploys to production on Fridays". What found something before finds the same. Counted by a script, not with people: with two or three remembered words 105 of 110 notes come on the screen, 15 before (experiment 340). The first count (experiment 330) had failed on one of eight conditions: a search with one word in two forms, "repo repos", showed 49 of 360 notes. The second count was made with other notes and without such searches, so this is still so.

**docs/limits.md**, behind "Editing on the notes page": "**The search on the notes page (since 0.2.N, experiment 340)** wants every word you type to be in the note. A whole question, or a word the note does not have, finds nothing: with two words of which one may be missing it was 29 of 118. It takes the endings off longer words. Two forms of one common word, such as `repo repos`, can therefore show many notes; one more word from the note narrows it down. It was counted by a script with English notes, not with people."

**plugin/skills/notes-page/SKILL.md**, "What the user can do on the page": "Filter notes and skills with the search box: the words in any order, with any ending; and by source: ..." This line is not in `variant.patch`, so the release commit names it as text beside what was counted.

**dev/SCOREBOARD.md**, when it is out: 105 of 110 with 236 notes, 0.2.N, E340, and beside it that 330 gave 157 of 167 with 360 notes and failed. The value of 0.2.137 stays in the last column.

**dev/drafts/** The folder moves to `evals/analysis/experiments/300-399/` with the record, as after 315.
