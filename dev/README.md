# Building the notes page

The page template in `skills/notes-page/scripts/notes-page.template.html` is generated. Edit `notes-page.src.html` here, then:

    npm install
    python3 build.py

The build embeds the two fonts, converts the palette from OKLCH to hex, prints the contrast ratios, and writes a sample page to `dev/sample/` using `sample-data.json`.

# Tests

    python3 test_si.py             # the hook script: prompts, session start, counts, the page data
    python3 test_secret_guard.py   # the secret guard
    python3 test_page.py           # the notes page in a real browser

`test_page.py` builds the page with the real hook script from generated profiles (empty, full, over the cap, 900 notes, odd characters, hostile text, Windows line endings, broken data and more) and opens each one in Chrome at desktop and phone width. It needs `pip install playwright` and a Chrome or Chromium; without them it says so and exits. `--shots DIR` saves screenshots, `-k word` runs the scenarios whose name contains the word.
