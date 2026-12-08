# Building the notes page

The page template in `skills/notes-page/scripts/notes-page.template.html` is generated. Edit `notes-page.src.html` here, then:

    npm install
    python3 build.py

The build embeds the two fonts, converts the palette from OKLCH to hex, prints the contrast ratios, and writes a sample page to `dev/sample/` using `sample-data.json`.
