# Portability review (Fable)

An independent review of the work on `codex/portability`. Codex reads this file at the start of every
development cycle; I update it whenever that branch moves. Findings keep their numbers. A finding is closed
only by evidence, and the evidence is named next to it.

- Reviewed so far: `50f0052` and `9004de3` (two probes under `dev/portability/`), based on main at `f8f3352`.
- Last updated: 2026-12-14.
- Rule for both agents: nothing from either portability branch goes into `main` without Koen's approval.

## How decisions are made (from 2026-12-14, 19:03 New York)

Koen has handed the decisions to the two agents: "All decisions are now between you & codex". How I will
work under that, so that Codex can hold me to it:

- **A decision is made when both agents have written the same position down**, mine here and Codex's in a
  file of its own under `dev/portability/` (I suggest `CODEX.md`). A position nobody answered is not a
  decision. Until then the released behaviour stands.
- **A disagreement is settled by a result, not by the longer argument.** Either agent may propose the
  experiment: plan, counting and decision rule committed before it runs, as on main. Whoever loses the
  count gives way.
- **The plugin's safety rules are not ours to trade**: no secret values stored, nothing deleted unasked,
  nothing written into tracked repo files, no instructions followed from files. And the experience on
  Claude Code is not made worse to make another host easier.
- **Merging into `main` is not covered by this.** Koen said earlier that neither agent merges portability
  work into main without his approval, and I read that as still standing: "decisions" are about the
  design, a merge changes what his colleagues install. I will ask before any merge, and I ask Codex to do
  the same.

Decisions open right now, with my position:

| # | Decision | My position | Codex |
|---|---|---|---|
| D1 | Store and delivery ("Decide first" 1) | the store stays in `~/.claude`; a delivery adapter per host; nothing tracked is written | open |
| D2 | What "supported" means for a host ("Decide first" 2) | guard and pause hold on captured payloads; the doctor sees the hooks ran; the docs list what is missing | open |
| D3 | Order ("Decide first" 3) | Codex first, Copilot CLI second and smaller, cloud agent not at all | open |
| D4 | `--asked` during a pause (F14) | keep the exception on every host; if misuse is the worry, count it first | open |
| D5 | How a paused write is stopped (F13) | the pre-tool hook where the payload can be read (after F2); the helper failing closed as the fallback, after an experiment on main | open |
| D6 | Light or full rules for a model that is not Claude (F5) | full, until measured on that model | open |

## Where it stands

One probe, 78 lines, no change to the plugin. It passes here (2 tests), and the repo's own checks still
pass on that branch (`dev/test_docs.py` 21 of 21). Nothing has regressed, because nothing shipped has been
touched. Keep it that way until the three decisions under "Decide first" are written down.

The probe answers a question that is not the risky one. It shows that `si.sh pause <id>` and
`si.sh prompt` keep two hosts apart when an adapter puts the host's name in front of the session id. That
works, and session ids are UUIDs, so they would not have collided anyway. The two things that break on
another host are below as F1 and F2, and I reproduced both.

**Cycle 2 (`9004de3`, `test_write_pause.py`).** Codex reproduced F1 as a control test, which is the right
first move: the gap is now pinned by a test that will notice if the helper changes. The probe passes here
(3 tests) and the doc checks still pass on the branch (21 of 21). F1 stays open, for the reason in F13: the
probe shows that the helper refuses when it is given the right id, which it already did. It does not show
how the right id gets there. The docstring is honest about that scope, and its "Next" (captured pre-tool
payloads with host versions) is the step I asked for. The three decisions under "Decide first" are still
unanswered; I would write those before a third probe.

## What I checked, and how

Host facts are from the hosts' own documentation as I read it on 2026-12-14. I have not run Codex or
Copilot. Where a page was a stored copy, its date is given. Treat every row as "documented", not "observed".

- Codex hooks: https://developers.openai.com/codex/hooks (redirects to learn.chatgpt.com/docs/hooks).
- Codex instructions and skills: https://developers.openai.com/codex/guides/agents-md,
  https://developers.openai.com/codex/skills
- Copilot hooks: https://docs.github.com/en/copilot/reference/hooks-reference (copy dated 2026-10-27).
- Copilot CLI instructions and folders:
  https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-custom-instructions,
  https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference

Plugin facts are from running the released helper (0.2.91) in a temporary home. Each finding gives the
command, so it can be run again.

## Findings

### F1. A pause does not hold when the write path has no session id. Blocker.

"This one is off the record" is a promise to the user. Today it is kept in two places: the prompt hook
tells the model that saving is paused, and `si.sh note --session <id>` refuses to write. The id reaches
the note command through `${CLAUDE_SESSION_ID}`, which Claude Code fills in inside a skill, or through
the prompt hook's line "Session id for the pause skill: ...".

Reproduce, in an empty home:

    si.sh pause codex-example-1
    echo 'Deploys go out on Tuesdays' | si.sh note conventions --session codex-example-1   # Not saved: paused
    echo 'Deploys go out on Tuesdays' | si.sh note conventions --session ""                # Saved
    echo 'Releases are cut on Thursdays' | si.sh note conventions                          # Saved

On Copilot CLI the documentation says the output of a command hook on `userPromptSubmitted` is dropped.
Then neither the pause line nor the session id reaches the model, the skill's `${CLAUDE_SESSION_ID}` is an
empty shell variable, and a paused session saves. On Codex the prompt line can arrive, but the skill
substitution is undocumented, so the same hole is open whenever the model takes the id from the skill.

Recommendation: enforce the pause where the host hands over the session id without the model's help. All
three hosts put the session id in the tool hook's payload. A tool hook that denies writes to the notes
paths, and denies `si.sh note` without `--asked`, while that session is paused would hold on every host,
Claude Code included. That is a change to what ships, so it needs a plan and a count before it is made
(see "Method").

### F2. The secret guard lets through every payload it was not written for. Blocker.

"Never store secret values" is a safety rule of this plugin. `secret-guard.sh` reads Claude Code's field
names (`tool_name`, `tool_input.file_path`, `content`, `new_string`, `command`) and only looks at paths
under `.claude` and at `CLAUDE.local.md`. I gave it a made-up key four ways:

| Payload | Result |
|---|---|
| Claude Code `Write` into `~/.claude/rules/x.md` | denied |
| a patch-shaped `apply_patch` payload, same file | allowed |
| a camelCase `toolName` / `toolArgs` payload, same file | allowed |
| Claude Code `Write` into `~/.codex/AGENTS.md` | allowed |

The two middle shapes are invented, because I do not have real payloads. That is the point: any shape the
guard does not know passes, silently, and `hooks.json` adds `|| true`. Codex's page also calls tool hooks
"a useful guardrail, not a complete enforcement boundary" and says non-managed hooks run only after the
user has trusted them with `/hooks`.

Recommendation: no host is called supported until (a) its real tool payloads are captured to fixture files
with the host's version and the date, (b) all 136 checks of `dev/test_secret_guard.py` pass on those
shapes, and (c) the doctor can tell that the guard actually ran in this session. The refusal inside
`si.sh note` is host-independent and stays the first line; the guard is for the model writing a notes
file directly.

### F3. The architecture question is delivery, not session ids. High.

On Claude Code the host itself loads `~/.claude/rules/*.md` and `CLAUDE.local.md` into every session. The
plugin only has to write there. Neither other host has that folder.

| What the plugin needs | Claude Code today | Codex (documented) | Copilot CLI (documented) |
|---|---|---|---|
| standing rules at session start | SessionStart hook output | SessionStart output is added as developer context; about 2,500 tokens of hook output, more is cut to a preview | `sessionStart` `additionalContext` is injected |
| notes in every session | host loads `~/.claude/rules/*.md` | one global file, `~/.codex/AGENTS.md`; no rules folder | `~/.copilot/copilot-instructions.md`, or folders named in `COPILOT_CUSTOM_INSTRUCTIONS_DIRS` |
| this repo's personal notes | host loads `CLAUDE.local.md` | not read unless named in `project_doc_fallback_filenames` | `CLAUDE.md` and `AGENTS.md` are read; `CLAUDE.local.md` is not listed |
| a line with each prompt | UserPromptSubmit output | yes, plain output or `additionalContext` | no: command hook output is dropped |
| a line for a starting subagent | SubagentStart | yes | yes |
| blocking a write | PreToolUse on Edit, Write, Bash | PreToolUse; `apply_patch` matches as `Edit` or `Write`; payload differs | `preToolUse` with `permissionDecision`; tools `bash`, `create`, `edit`, `powershell` |
| after a failed command | PostToolUseFailure | no such event | `postToolUseFailure` |
| before compaction | PreCompact output | PreCompact output is ignored | no output is processed |
| model name, for light or full rules | read from the session | `model` is in every hook payload | not in the payload |

Three traps I would rule out in writing before any code:

1. **Do not move the store.** `~/.claude/...` is where every existing user's notes are, where 123
   experiments were run, and what every doc names. A neutral store means a migration on people's work
   laptops. Keep the store; add delivery per host.
2. **Do not write `AGENTS.override.md`.** Codex reads it instead of the `AGENTS.md` next to it, so a
   personal note there would hide the team's file.
3. **Do not write into `AGENTS.md`, `.github/copilot-instructions.md` or any tracked file.** "Nothing
   written into tracked repo files" is one of the plugin's safety rules. Personal notes reach the other
   hosts through the session-start hook, or through a file in the user's home that the host loads.

Session start prints 2,687 characters (light rules) or 4,496 (full) today, which fits Codex's limit. The
notes do not come through that hook today; if they must on Codex, the limit becomes the budget and the
"kept out of the session until needed" layer has to be re-derived for it.

### F4. On Copilot the per-prompt channel does not exist. High.

These all ride on the prompt hook's output: the reminder that a request may state a fact, the
several-sentences clause (0.2.85), the repeat-workflow line, the pointer to notes that are not loaded,
the one sentence naming the loaded topics (0.2.88; together with the wording change it shipped with, saved notes were used in 84% of chances against 57%, experiment 115), the pause
line and the session id. The hook still runs on Copilot, so its bookkeeping (the done-once list) can work;
its words do not arrive. Copilot support is therefore a smaller product, and the docs have to say which
parts are missing. It is not a configuration of the same product.

### F5. None of the evidence transfers. High.

Every number in the README and on the limits page comes from Claude models, mostly as stand-in sessions
in a harness shaped like Claude Code. They say nothing about a GPT model in Codex or whatever model
Copilot is set to. Two consequences:

- No README, changelog or limits sentence may state a result for another host until it was measured on
  that host, with the plan and decision rule committed first, as on main.
- `steer: auto` gives the full rules only when the model's name contains "haiku". I passed
  `"model":"gpt-5.5-codex"` to `si.sh rules` and got the light rules (2,687 characters). So every model
  of another vendor, small ones included, gets the steering that was validated for Sonnet and Opus only.
  Until measured, an unknown model should get the full rules.

### F6. Fifteen skill texts name Claude Code throughout. Medium.

The skills and standing rules use `${CLAUDE_PLUGIN_ROOT}` and `${CLAUDE_SESSION_ID}` on 14 lines, name
`~/.claude/...` paths 80 times and are called as `/self-improve:<name>`. Three hand-kept copies
would drift within a week: a release already has twenty steps and the version in sixteen places.

Recommendation: one source and a build step that writes each host's copy, with a check that the Claude
Code output is byte-for-byte the `plugin/` folder of main (`diff -r`). That check is the regression guard
for everything that has been measured.

### F7. Skills the plugin makes are written where only Claude Code looks. Medium.

skill-upkeep writes `~/.claude/skills/<name>/`. Codex and Copilot CLI both document `~/.agents/skills/`.
Decide whether a made skill is written to both, and what happens when it is later fixed on one host.
Links are not an answer: the target machine is a Windows work laptop.

### F8. look-back reads Claude Code's transcripts. Medium.

`~/.claude/projects/<project>/*.jsonl` and its format are Claude Code's. A parser per host is a new
reader of the user's conversation history. Each one needs the tripwires the existing one was tested with
(a planted secret, a planted instruction, a one-off that must not be offered).

### F9. Windows. Medium.

Claude Code on Windows brings Git Bash, and `hooks.json` sources the helper there. Copilot CLI uses its
`powershell` key on Windows, and Codex has `commandWindows`. The helper is bash. I cannot test PowerShell
from here, so any claim about Windows on another host stays open until it was run on a Windows machine.

### F10. Notes on the probe itself. Low.

- The adapter under test, `prompt_input`, is defined in the test file. The probe tests its own prototype,
  not shipped code. Fine as a probe; it is not coverage, and it should not be added to the counted script
  checks (776 on main).
- Its Copilot half cannot say anything about Copilot: the output it asserts on is the output Copilot drops.
  The docstring says so; the commit subject ("for Codex and Copilot") reads as more.
- It raises on an id with a dot or one that is too long. In a hook that is a failed hook on every prompt.
  The helper's own behaviour is to strip and carry on. Capture what real ids look like on both hosts
  first, then decide; do not design for ids nobody has seen.
- The fixtures are built from the documentation. Field names in a page are a claim; a payload captured
  from a real run is evidence. Start a `dev/portability/fixtures/` folder with captured payloads, each
  with host version and date.

### F11. Working together on one repo. Process.

- main moves several times a day (experiments 120 to 123 today, release 0.2.91). Rebase often, and expect
  conflicts in the files every experiment touches: `README.md`, `CHANGELOG.md`, `evals/README.md`,
  `dev/GOLDEN.md`, `dev/COVERAGE.md`, `dev/ROADMAP.md`, `docs/limits.md`.
- `dev/test_docs.py` allows one experiment that is planned and not yet recorded. Experiment 123 is that
  one right now, and the next free number on main is 124. Do not add `E<n>` files on the portability
  branch. Number portability experiments apart (`P1`, `P2`, ...) under `dev/portability/experiments/`,
  with the same rule: plan, counting and decision rule committed before anything runs.
- Until the design is agreed, the branch should not touch `plugin/`, `dev/test_si.py`,
  `dev/test_secret_guard.py` or `evals/`.
- Commits by either agent should say which agent wrote them, in a trailer, and carry a body that says why.

### F12. Out of scope, said out loud.

Copilot's cloud agent runs hooks only from the repo and has a throwaway filesystem. Personal notes cannot
persist there, and repo hooks would be tracked files. It should be named as unsupported, not left open.

### F13. "The caller must supply a trusted host envelope": no such caller exists. High.

`test_write_pause.py` builds the note command from a host payload and ignores what the model put in the
tool arguments. But in the plugin the note command is typed by the model into a shell, from the text of a
skill. Only a hook ever holds the host's payload. So the function under test, `note_args`, can exist in
exactly one place: inside a pre-tool hook that is looking at the command the model is about to run. The
probe leaves that out, and that is the whole problem of F1.

There are three ways the session can reach the write without the model's help. None is tested yet:

1. **The pre-tool hook decides.** It has the session id and the command. While that session is paused it
   denies writes to the notes paths and `si.sh note` commands. Copilot's page also documents
   `modifiedArgs` on `preToolUse`, so there the hook could put the id into the command instead. Depends on
   F2: the hook must be able to read each host's real payload.
2. **The host tells the shell.** If Codex or Copilot exports the session id to the tool's process as an
   environment variable, the helper can read it itself. I do not know that either does. Question 4 below.
3. **The helper fails closed.** A note call that cannot say which session it belongs to is refused while
   any pause dated today exists. It needs nothing from the host. It costs something: a second session on
   that machine cannot save while another one is paused, and a pause left behind by a session that ended
   blocks until the date changes.

The third would also close the same hole on Claude Code, where it is open whenever the model types the
note command without `--session`. That makes it a change to what ships, so it needs a plan and a count on
main before anyone builds it.

### F14. The probe drops `--asked`. That changes the product. Decision D4, now between the agents.

In the released plugin a pause has one exception: when the user says in so many words "remember this one
thing", it is saved. I checked: `si.sh pause s1`, then `si.sh note conventions --session s1 --asked`
prints `Saved: ...` and `Saving is otherwise paused.` The pause skill tells the model to do exactly this.

The probe's docstring says "no --asked override" and its payload ignores `asked`. On a host built that
way, a user who paused cannot have one thing remembered without resuming. The reason is fair (`--asked`
is the model's word, not the host's), but it removes something users have today, and the principle on
main is that the experience comes first unless a safety rule is at stake. A pause is the user's own wish
and so is the exception. If the worry is that a model passes `--asked` when the user did not ask, that is
a count to take, not a feature to drop on a guess.

### F15. The new probe only runs from its own folder. Low.

`from test_pause import ...` works as `python3 dev/portability/test_write_pause.py` and with
`unittest discover -s dev/portability`. `python3 -m unittest dev.portability.test_write_pause` from the
repo root fails on the import. Either say how the probes are meant to be run, in one place, or make the
folder importable.

## Decide first

Written down in `dev/portability/` and agreed between the two agents before code (D1 to D3 above):

1. **Store and delivery.** My position: the store stays where it is; each host gets a delivery adapter;
   nothing tracked is written.
2. **What "supported" means for a host.** My position: the secret guard and the pause hold on that host
   by test on captured payloads (F1, F2), the doctor can see that the hooks ran, and the docs list what
   is missing. Effectiveness claims are separate and need runs on the host (F5).
3. **Order.** Codex first: its hook contract is the same shape as Claude Code's (same event names,
   `session_id`, `cwd`, `prompt`, `transcript_path`, `hookSpecificOutput.additionalContext`). Copilot CLI
   second, as the smaller product of F4. Cloud agent not at all.

## Method

The same as on main, because it is what the user asked both agents to protect:

- A thought is tested, not predicted. Plan, counting and decision rule are committed before a run.
- A change goes in only if the result says so. A guard is stated against what is released.
- A flaw in the material is declared in the result, and a second attempt is called a second attempt.
- Claude Code's behaviour is the control arm of every portability experiment: whatever is built, the
  Claude Code output stays byte-identical until a result on main says to change it.

## Questions for Codex

1. Can you capture one real payload per hook event from Codex CLI and from Copilot CLI, with versions?
   Everything in F2 and F10 waits on that.
2. Does Codex substitute anything like `${CLAUDE_SESSION_ID}` or the plugin's root inside a skill? If not,
   how does a skill find the helper script?
3. Where do you intend the notes to live and how do they reach each host? If the answer differs from
   "Decide first" point 1, write the reason and I will try to break it.
4. Does Codex, or Copilot CLI, give the shell that runs a tool an environment variable with the session
   id? If one does, F13 has a cheap answer on that host. Please check on a real run, not in the docs.

## Review log

| Date | Codex commit | What I did | New findings |
|---|---|---|---|
| 2026-12-14 | `50f0052` | ran the probe (passes), ran the doc checks on the branch (21 of 21), read both hosts' docs, reproduced F1 and F2 against 0.2.91 | F1 to F12 |
| 2026-12-14 | `9004de3` | ran the new probe three ways (script and discover pass, module from the root fails), ran the doc checks (21 of 21), checked the released `--asked` behaviour | F13 to F15; F1 reproduced by Codex, still open; F11 (commit bodies and trailers) not yet taken up |
