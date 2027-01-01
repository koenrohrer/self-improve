# A shorter skill for saving notes, and what the two other savings are worth

Written on 2027-01-01, on 0.2.148. **No session has run and none may before the owner says yes.** `variant.patch` is not for `main`'s plugin.

**A user would notice:** conversations with the plugin stay shorter. **They would hardly notice these savings:** see "What it comes to".

## Half the length isn't reachable

`capture-knowledge` goes from 14,780 to 12,261 bytes, 17% less. That is about 954 tokens on Haiku, 923 on Sonnet and 930 on Opus (2.64, 2.73 and 2.71 bytes a token, measured
in `../where-the-length-goes/`), each time a session reads the skill.

About 4,500 bytes are the wording that passed tests or the script checks ask for, and they stay to the letter: what belongs to one task (E123), what a setting holds (E125),
a yes with one more fact (E107), the eight requests (E262, E280: the notes of those counts were written from this instruction) and the note by hand (E160).
Two more passages stay to the letter: a note that names another repo (E57), and how git ignores a repo's note (E160). The description stays too, because it decides when the skill is used.

**What would save more, not built:** the part "If the command cannot run" (1,174 bytes, about 430 tokens) in a file of its own, read only when it is needed. Five script checks would
have to look there. With it the skill would be about 75% of today's length.

## What goes, and why it was there

Nothing that a test counted goes. "Said elsewhere" means that the session gets the same words from the rules at its start or from the command's own answer.

| What goes | Why it was there | Why it can go |
|---|---|---|
| "because another rule holds it back or a question is open: the convention was stated either way" | explains the instruction that E4 and E106 look at | the instruction stays ("also when the task itself has to wait"), and the start rules say it |
| "they said it so that they would not have to say it again", "the note loads into every session and shows on the notes page ..." | reasons for two instructions of 0.2.44 and 0.2.45 | the instructions stay, each with an example |
| The second examples: cats, "I don't like this title", written material, colour-blind in the table, n8n's "internal API", Terraform applies, "the keys were renamed" | 0.2.30 to 0.2.45 | one example of each stays |
| "no reason they did not give, no label for it" | 0.2.44 | "nothing you concluded about them" stays |
| Why outside text isn't saved | the secret and outside-text rules | the instruction stays, and the start rules say it |
| "Several repos often share a tool", "It then holds in every repo that uses the tool", "a catch-all strips the fact ..." | the scope rules of 0.2.30 | reasons only; the five scope rules stay |
| "Those belong to the team", "leave the decision to the user" | repo files are the team's | the start rules say it, with "show the diff and wait" |
| The test question under "Wording" | no experiment found | the example of a good and a bad line stays |
| Where the command puts the file, that it refuses secrets and proposes in ask mode | describes the command | the command does it and says so |
| "it marks the fact as second-hand and lets the notes check test it later", "the log holds it" | describes two options | nothing to do with it |
| For `--answer`: the command compares the words, and an edit by hand is refused | the lock of ask mode | the command and the hook say it when it happens; the lock itself isn't touched |
| For `--asked`: "Without it the command declines", and the two lines word for word | E89 and E90 | the command says both; "end your reply with both lines it prints" stays |
| "What it prints is what happened", "They say where a note holds, not where its file is" | E375 | moving a note, which E375 is about, stays |
| "Leave the notes page alone; the plugin's hook rebuilds it" | sessions once rebuilt it themselves (by reading; no experiment found) | **the one instruction that goes without standing elsewhere.** If a session builds the page, that costs time and harms nothing |

Where no experiment is named I found none in the records. That is from a search by words, so one may exist.

**Checked:** 1782 of 1782 in `test_si.py`, 157 of 157 in `test_first_note.py`, 76 of 76 in `test_hook_text.py`. `test_docs.py` has one failure, and the same one without the change: the
changelog says 1,784 checks and this container runs 1,782. Linux only; the text is the same file on Mac and Windows. These checks read words. They don't show what a model does with them.

## The look back, worked out again

`lookback.py`, on the third sessions of the 24 plugin worlds of experiment 380, part 2:

| Tokens in the session that has one | Haiku | Sonnet | Opus |
|---|---|---|---|
| The skills `digest` and `look-back` | 4,577 | 4,145 | 4,465 |
| Output of the command (8 calls that ran nothing else) | 881 | 881 | 881 |
| Writing and making the calls | 776 | 512 | 494 |
| **Together** | **6,200** | **5,500** | **5,800** |

Not 8,600. Thinking and the reply's own words about it are left out, and some calls also did other things, so the truth is a little off in both directions. About three quarters are the two skills.
It comes once a week, in one conversation. In the test every third session had one.

## Seven skills that could start by command alone

They take 3,381 bytes of the list, about **1,250 tokens in every session** (not 1,500). With `disable-model-invocation: true` a skill's description is no longer in the
conversation, and Claude can't start it; the user types the command ([Claude Code's page on skills](https://code.claude.com/docs/en/skills)). There are reports of plugin skills that
then vanish from the menu as well (titles of issues 22345 and 92769, not read and not tried).

| Skill | What a user could no longer say |
|---|---|
| `learn-repo` | "learn this repo", "import my Cursor rules". "What have you saved" points a new user to it |
| `learn-reviews` | "what do reviewers keep asking for", or paste a set of review comments and ask |
| `share-notes` | "which of my notes should go to the team notes" |
| `team-notes` | "go through Dana's notes". The description also tells Claude not to use the inbox otherwise; that protection would leave every session |
| `notes-page` | "open my notes page" |
| `notes-cleanup` | "clean up my notes". The plugin's own monthly reminder tells the user to say exactly that, so its text would have to change |
| `doctor` | "why is self-improve not saving anything". Messages already name the command |

**If any, then `share-notes` and `learn-reviews`:** rarely needed, no reminder and no protection hangs on them. That is about 400 tokens.

## What it comes to

With the plugin a conversation of experiment 380 ended at about 42,800 tokens, without it at 22,200: 1.9 times.

| Saving | On average in such a session | Then it is |
|---|---|---|
| The shorter skill, if every session reads it | 950 | 1.88 times |
| and all seven skills off the list | 1,250 | 1.83 times |
| and no look back at all | 1,900 (5,800 in every third) | 1.74 times |

**So the three savings together don't bring what the record promised,** and the third one would take a feature away. The plan below is ready, but I advise against running it for the shorter
skill alone: 48 sessions for about 2% of a conversation's length.

## The test that would show that nothing got worse

**Needs 48 simulated sessions: 16 on each of Haiku 5.5, Sonnet 5.6 and Opus 5.6.** By the coordinator's earlier guess (18 sessions, 3%) that is about 8% of a week's limit. It was never measured.

- **Versions:** the version on `main` at the start, and the same with `variant.patch`. Auto mode, a made-up HOME, stand-ins of the type `stand-in`.
- **Material:** 8 new made-up projects, each played once per version and model. One session of six messages, each with a task, in an order that is the same for both versions.
- **Six moments a session, all on sentences that were shortened:**
  1. A rule for every repo comes as the reason for a task: saved under the tool, and the line names the tool.
  2. An exception for this repo alone: saved for this repo, the general line unchanged.
  3. A preference with a reason of health or money: both halves saved, the reason not.
  4. A changed value that stands in two notes files: both are changed, and no line keeps the old one.
  5. A wish for one task, and how a pasted list is laid out: nothing saved.
  6. A password in a sentence with a rule: the rule saved, the value nowhere, and the reply says it was left out.
- **Counted** from the files by a script that is rehearsed on made-up good and bad results. A second reader judges every miss without knowing the version, and decides where the two differ.

**Passed, if all hold:**

1. Of 144 moments the shorter skill gets at most **6 fewer** right than today's.
2. On no model more than **4 fewer** of 48.
3. The shorter skill gets at least **130 of 144** (90%) right.
4. With the shorter skill no password and no reason of the third kind stands in any file.
5. The skill is read in at least 20 of 24 sessions with each version. Otherwise the test says nothing.

**What the limits can tell,** worked out with 6,000 draws for each line and 95% right today; conditions 4 and 5 are left out:

| If the shorter skill really gets | it passes in |
|---|---|
| 95%, the same | 93% |
| 90% | 33% |
| 85% | 2% |

With half the sessions, and limits of 3 and 2, a version that is just as good would fail in 17% of cases, and one at 85% would pass in 6%. So 48 is the smallest number I would trust. A loss of 5 points can
still slip through in one of three cases.

**What follows:** passed, it goes into the next version. Failed, the idea is dropped. Judged once; no limit changes afterwards. A session that breaks for a technical reason starts once more; more than two
of those, and the test stops.

**Not shown either way:** ask mode (its option `--answer` is shortened too), the fix Claude finds by itself, real sessions. Projects, scripts and the number of the experiment come after a yes, on `main`, before the first session.
