# Building the notes page

The page template in `plugin/skills/notes-page/scripts/notes-page.template.html` is generated. Edit `notes-page.src.html` here, then:

    npm install
    python3 build.py

The build embeds the two fonts, converts the palette from OKLCH to hex, prints the contrast ratios, and writes a sample page to `dev/sample/` using `sample-data.json`.

# Tests

    python3 test_si.py             # the hook script: prompts, session start, counts, the page data
    python3 test_secret_guard.py   # the secret guard
    python3 test_page.py           # the notes page in a real browser
    python3 test_docs.py           # the docs keep step with the plugin: versions, changelog, experiment record, counts
    python3 release_audit.py       # every release in the git history against the steps of RELEASING.md

`test_page.py` builds the page with the real hook script from generated profiles (empty, full, over the cap, 900 notes, odd characters, hostile text, Windows line endings, broken data and more) and opens each one in Chrome at desktop and phone width. It needs `pip install playwright` and a Chrome or Chromium; without them it says so and exits. `--shots DIR` saves screenshots, `-k word` runs the scenarios whose name contains the word.

## Pictures in the README

- `python3 dev/mock_shots.py` builds the notes page from an invented profile and writes the screenshots in `assets/`. Nothing in that profile is real.
- `python3 dev/strand_font.py` draws the display typeface, Strand, into `dev/fonts/`: letters laid out of parallel wires, like the page's rope. `build.py` embeds it, so run both after changing a letter. Needs numpy, fontTools and brotli.
- `python3 dev/readme_art.py` draws the README's five pictures into `assets/readme/`, light and dark, in the notes page's look: its two typefaces as outlines, its palette, its rings and wires. The numbers in them (version, experiments, sessions, checks) are read from the repo, so it is run again whenever one changes; `--check` says whether the files are current, and `test_docs.py` runs that.

`ROADMAP.md` is the plan after 0.2.36: five changes to the design, each with the test that decides whether it ships.
