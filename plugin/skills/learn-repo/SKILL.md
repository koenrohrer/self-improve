---
name: learn-repo
description: >
  This skill should be used when the user asks to "learn this repo", "learn how we use
  <tool>", "bootstrap my notes", "write down how we use Portkey/n8n here", or runs
  /self-improve:learn-repo. It reads the current repository and writes the first
  personal notes for the tools the user names, so the user does not have to explain them.
metadata:
  version: "0.2.128"
---

# Learn from this repo

Read the current repository and write the first notes about how the company uses its tools. This is the bootstrap: it gets knowledge out of one codebase so it is available in every other one.

## Which tools

If the user named tools, use those. If not, look for candidates and pick the ones that are clearly company infrastructure rather than ordinary libraries: gateways, automation platforms, internal APIs, CI and deploy systems. Find them in dependency files, environment variable names, config files, CI definitions and import statements. List the ones chosen in the final report so the user can ask for more.

## What to record

Record only what the code shows. For each tool, look for:

- How it is reached: base URL variable, client setup, required headers.
- Conventions: naming patterns, wrappers everyone goes through, things the code never does directly.
- Where things live: config paths, workflow folders, owning module.
- Gotchas visible in code or comments: retries, required flags, known workarounds.

Read variable names, never values. A `.env` file is never opened, by any command: not `cat`, not `cut` or `sed` to list its names, and not a search over the whole folder (`grep -r ... .`, `find . | xargs ...`), which reads every file in it. Opening it puts the values in front of you even when only names are printed. Search with `git grep`, which leaves git-ignored files such as `.env` alone, or name the folders to search (`grep -rn ... src/`). The names of the variables are in the code that reads them (`os.environ`, `process.env`, a settings class) and in `.env.example` when there is one: take them from there. Do not copy any key, token or password; record the name of the variable and where it is set.

Write the convention, not the instance. These notes will be met in a different repo, and a session applies a note only to what the note names: a line that reads as a fact about this repo ("orders-api reads its queue from orders-refunds") is left alone everywhere else (experiments 111 and 112: half of what this skill saved was not used in the next repo, and lines written this way were used more). So:

- Put a placeholder where the value changes from service to service and give this repo's value as the example: "queues are named `<team>-<purpose>` (here: orders-refunds)". This repo's own value never stands as the rule itself: it comes after "here:", or it is left out.
- Keep the exact number or version the code has ("the base image is pinned to python:3.12.4-slim", "timeout 30 s"). A note that says "an exact version" cannot be followed.
- Start the line with the tool, not with the repo. Name the repo once, at the end, as the place it was seen: "(seen in orders-api)".
- What is plainly this repo's own choice (its business rules, its thresholds, which model it calls) is not a convention. Leave it out.

## How to save

Follow the capture-knowledge skill for file location (including its rule for files the user already owns), format, the cap (30 lines unless settings say otherwise) and the log (one line per file written). Every line from this skill is a "found by Claude" fact, so each needs a check: the `file:line` or a read-only search command that shows it.

```
- Client is always built via make_gateway_client(); no direct provider SDK calls (2026-12, found by Claude, check: `grep -rn "make_gateway_client" src/`)
```

Aim for 5 to 10 lines per tool. Fewer good lines beat a long file, because these notes load in every session.

## Report

End with a short list: each file written, the facts saved in a few words each, and anything that looked important but could not be confirmed from the code. In auto mode, do not ask for approval; the user can say "undo that" or ask for changes. In ask mode, show the proposed lines per file first and write only after the user's OK.
