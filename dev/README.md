# Building the notes page

The page template in `plugin/skills/notes-page/scripts/notes-page.template.html` is generated. Edit `notes-page.src.html` here, then:

    npm install
    python3 build.py

The build embeds the two fonts, converts the palette from OKLCH to hex, prints the contrast ratios, and writes a sample page to `dev/sample/` using `sample-data.json`.

# Tests

    python3 check.py --changed     # while working: the sections of test_si.py that your change can reach, and seven smaller test files in full: a minute or two
    python3 check.py               # all of test_si.py's sections side by side: the same checks in about a third of the time
    python3 release.py check       # every check of a release at the same time, and a scan for secrets and personal data
    python3 release.py push "..."  # the same for a change that is no release: check, commit, push; stops at the first miss
    python3 release.py ship "..."  # check, commit, audit, push, and prove an installed copy gets it; stops at the first miss

What those run, each also on its own:

    python3 test_si.py             # the hook script, in order in one process: the reference check.py is measured against
    python3 test_secret_guard.py   # the secret guard
    python3 test_hook_text.py      # each hook's text does the same in every shell of this computer
    python test_windows.py both    # on Windows only: PowerShell beside bash; `alone` where there is no bash
    python test_windows_app.py     # on GitHub's Windows machine only: the real Claude Code without a bash
    python3 test_page.py           # the notes page in a real browser
    python3 test_experiments_page.py   # every number on evals/experiments.html against the repo; --bite changes the numbers one at a time
    python3 demo.py --check            # the demo shows what the scripts print today
    python3 test_docs.py           # the docs keep step with the plugin: versions, changelog, experiment record, counts
    python3 release_audit.py       # every release in the git history against the steps of RELEASING.md
    python3 test_real.py           # evals/harness/real.py in dry mode: no call to a model

`check.py --changed` needs to know which functions each section runs: `python3 check.py --map` notes that (half a minute; again
after a section or a function was added). GitHub runs all of them but `release_audit.py` on every push to `main`, on Ubuntu 26.04 and 24.04, macOS 15 and Windows 2025
(`.github/workflows/checks.yml`), the notes page in a real browser included. A commit that changes only plans, records or docs, on code that
already passed every check, gets `test_docs.py` and `test_hook_text.py` alone; `scope.py` decides, and names what counts as docs.

`test_page.py` builds the page with the real hook script from generated profiles (empty, full, over the cap, 900 notes, odd characters, hostile text, Windows line endings, broken data and more) and opens each one in Chrome at desktop and phone width. It needs `pip install playwright` and a Chrome or Chromium; without them it says so and exits. `--shots DIR` saves screenshots, `-k word` runs the scenarios whose name contains the word.

## Pictures in the README

- `python3 dev/demo.py` runs four commands of `si.sh` in an empty home and writes the demo from what they print: `docs/demo.md` and four pictures in `assets/readme/`. Run it again when one of those texts changes. Needs bash and git.
- `python3 dev/mock_shots.py` builds the notes page from an invented profile and writes the screenshots in `assets/`. Nothing in that profile is real.
- `python3 dev/strand_font.py` draws the display typeface, Strand, into `dev/fonts/`: letters laid out of parallel wires, like the page's rope. `build.py` embeds it, so run both after changing a letter. Needs numpy, fontTools and brotli.
- `python3 dev/readme_art.py` draws the README's five pictures into `assets/readme/`, light and dark, in the notes page's look: its two typefaces as outlines, its palette, its rings and wires. The numbers in them (version, experiments, sessions, checks) are read from the repo, so it is run again whenever one changes; `--check` says whether the files are current, and `test_docs.py` runs that.

## Where to find what

`HANDOFF.md` is where to start: the state of things and the rules. `IMPROVEMENTS.md` is the work list, with what "done" means for each item. `PRINCIPLES.md`, `RELEASING.md` and `DEFINITION_OF_DONE.md` say how
work is done, `GOLDEN.md` and `COVERAGE.md` what has been tested. `SCOREBOARD.md` has one number per feature (a draft). `portability/` is the Codex agent's work on other apps: plans, test
tools and prototypes, nothing the plugin uses. `aiaddr.py` looks for lines in a repo that are addressed to AI assistants; it was used
for one measurement (`evals/analysis/data/lines_addressed_to_assistants.json`).

`ROADMAP.md` is the plan after 0.2.36: five changes to the design, each with the test that decides whether it ships.
