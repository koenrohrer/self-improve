# Experiment 109: the notes page, brought in line with the README's pictures

Written and committed before the page was changed. No sessions: the page is a file a browser opens, so
the run is a real browser on both versions of the plugin.

## Why

The owner asked for the notes page to match the design choices of the new README (commit `ded9961`). The
README took its colours, typefaces and cubes from the page, then went further in five places. Looking at
the released page (0.2.86) next to the README's pictures, and at the page built from an empty profile,
also turned up three things that are plainly wrong and have nothing to do with taste.

Seen on the released page before this plan was written (each is checked again in the run, by script):

- **A1, a full-page capture is half white.** The page background is fixed to the window. A capture of the
  whole page (the browser's "save full page" screenshot) paints it for the first screen only: below
  that the page is white with pale text on it. Seen at 1280 px, dark theme, from 900 px down.
- **A2, the empty page breaks a sentence into a column.** With no change log, "Nothing has changed yet."
  is set in the date column and wraps one word per line (four lines).
- **A3, the empty page says nothing useful.** A new user sees "No files yet." and "Nothing to show yet."
  The first page a person opens after installing is the one that explains least.

## What changes (the variant)

From the README's pictures, into the page:

1. **The title is cut hard.** A deeper, stepped extrusion in the darker blue and no soft blurred shadow,
   as on the README's first picture.
2. **One sign for a note: the cube.** The flat squares in the legend, the list rows, the filter buttons
   and the skills list become the same small cubes the trays and the README use: light for what the user
   said, amber for what Claude proved, hollow for a line with no source, a dotted outline for a free slot.
   A skill the plugin fixed is the user's cube with an amber top.
3. **Words that are data are set as words.** Who a note came from, its month, the filter buttons, the
   status names, the dates in the side column and the confirmation message go from 11 px pixel capitals to
   sentence case in the text face at 12 px or more. Pixel capitals stay for the frame (section names,
   counts, keys to press), which is how the README uses them.
4. **Blocks drop into their trays once, on load**, as in the README's first picture. Not on the reload
   after a change, and not at all when the system asks for reduced motion.
5. **The empty page shows the three ways in**, in the README's words, with one thing to copy ("learn this
   repo"), and an empty tray in place of "No files yet."

Fixes: A1 (the background is painted for the whole page), A2 (the sentence gets the full width).

Not changed: the data the page reads (so `hooks/si.sh`, the skill's by-hand path and `notes-page.ps1`
are untouched, and the PowerShell script is still not run here), the layout of head, side column and
list, the window frames, the palette, the fonts, every word of the notes themselves.

## Design

Two copies of the plugin: `/tmp/plugin-e109r` (0.2.86 as released) and `/tmp/plugin-e109v` (the same with
the variant's template). The variant is built from `dev/notes-page.src.html` by `dev/build.py` and kept as
`E109-variant.patch` against `plugin/`; the patch is committed before the judged run. Drawing and
adjusting the variant before that commit is development, not the run.

The run is `dev/test_page.py` on each copy (it reads the plugin folder from `SI_PLUGIN_ROOT`, added with
this plan), with the new checks below added to it. The script builds pages through the real `si.sh page`
from made-up profiles and opens them in Chrome.

## Counting

Existing checks: all 750 of `dev/test_page.py` as it stands at this commit (750 of 750 on 0.2.86).

New checks, each on both copies:

- **N1 (A1):** typical page, dark theme, 1280 px, captured whole: the pixel 3 px in from the bottom-left
  corner is dark (red + green + blue under 200).
- **N2 (A2):** empty page, 1280 px: the element holding "Nothing has changed yet." is at most two lines
  high.
- **N3 (A3):** empty page, 1280 and 390 px: the page names the three ways ("You tell it", "It works it
  out", "You ask twice"), has one empty tray and no block, and its copy button puts "learn this repo" on
  the clipboard. A page with one note shows none of this.
- **N4:** typical page, reduced motion: no block has a running animation. Without reduced motion: 1.5 s
  after load every block is at rest and fully opaque, and a click on a block still opens its note.
- **N5:** typical, empty and long-name pages at 320 px: no sideways scroll.
- **N6:** no text set in the pixel face is longer than 40 characters on the typical page with a row open
  and a confirmation message showing (long sentences in pixel capitals are what change 3 removes).
- **N7:** the template is at most 6,000 bytes larger than the released one (124,734).
- **N8:** `dev/build.py` prints the contrast of every text colour on every ground it is used on, both
  themes; each is 4.5 or more.

Looked at, not counted (the screenshots go to the owner): typical, empty and skills-only pages in both
themes at 1280 and 390 px; a row hovered and a row open in both themes, where a cube sits on the blue
bar.

## What follows, fixed beforehand

- The variant is released as 0.2.87 if, on the variant copy, every existing check passes and N1 to N8
  pass. An existing check that asserts wording this plan changes on purpose (the two empty-page
  sentences) may be changed to the new wording; each one is named in the result.
- If any other existing check fails, or a new one does, the variant is not released as it is. A changed
  variant is a second attempt, with a new patch committed first, and is declared as one.
- The released copy is run on the same checks so that A1 to A3 are shown by script and not only by eye.
  If the released copy passes N1 or N2, the fault I described was not real: the result says so and the
  fix for it is dropped from the release notes.
- Whether the page looks right next to the README is the owner's call. Nothing here measures it, and the
  result will not claim it.

## What this cannot show

One browser engine (Chrome), on Linux. Not Windows, not Safari, not Firefox. Not whether the drop-in is
pleasant on a slow machine. Not how the page looks with a real profile: the profiles are made up.

## Result

Run on 2026-12-13 with `dev/test_page.py` at commit `f1a4ac0` on both copies (`data/e109_by_hand.json`).
No sessions.

| | 0.2.86 as released | the variant |
|---|---|---|
| the 750 checks that existed | 750 of 750 | 750 of 750 |
| the 36 new checks (N1 to N7) | 26 of 36 | 36 of 36 |
| all | 776 of 786 | 786 of 786 |

The ten the released page fails, each read in the output:

- **N1:** the capture of the whole page (2,240 px high, dark theme) ends in a white pixel, (255, 255, 255). A1 is real.
- **N2:** "Nothing has changed yet." is 85 px high at a line height of 19.5 px: four lines. A2 is real.
- **N3:** six checks, three at each of 1280 and 390 px: no three ways, no tray, no button. A3, by construction.
- **N5:** at 320 px the filter button "No source 1" runs past the right edge of the typical page. This one I
  had not seen before the plan; the check found it.
- **N6:** the file paths under each window title are set in the pixel face (three listed, each over 40
  characters).

N4 (motion) and N7 (size) pass on the released page because it has no motion and is the size it is.

On the variant: N7, the template is 129,968 bytes, 5,234 more than before, under the 6,000 allowed. N8,
`dev/build.py` now prints thirteen pairs of text colour and ground per theme and stops under 4.5: the lowest
is 4.92 in the light theme (labels on the paper at its far corner) and 7.14 in the dark one.

No existing check was changed. The plan allowed changing two that assert empty-page wording; neither needed
it, because the sentences they look for are still on the page.

## Decision

By the first clause: every existing check and N1 to N8 pass on the variant. Released as **0.2.87**: the
patch applied to `plugin/` and compared with the tested copy, byte for byte; the template built again from
the source is the same file.

## Declared

- **The head is laid out differently, which the plan said it would not be.** The plan listed "the layout of
  head, side column and list" under not changed. In the variant the title is larger (55 px from 44 at full
  width), the sentence under it runs the full width with the count in the stronger voice, and the legend has
  its own line. The side column and the list are where they were. I should have written the plan after
  drawing the head, or left the head out of that list.
- **Two changes are in the variant that the plan does not list.** On phones of 360 px and under, the filter
  buttons lose their cubes so the row fits (N5 found the overflow, and it is there on the released page too).
  A repo folder's name next to a window title was shown in capitals because the label was; it is now shown
  as it is spelled.
- **The new checks were tried on both copies while the variant was being drawn**, before the patch was
  committed. That is how the 320 px fault was found and fixed in time. The judged run after the commit
  therefore confirms the variant; it did not surprise it.
- N8 lives in `dev/build.py`, not in the browser test: the build stops if a pair falls under 4.5.
- One refactor in the test: the long-text profile became a function so a second scenario can open it at
  320 px. Its checks are unchanged.
- An unused colour (`--soft`, the title's old blurred shadow) was removed from the palette.
- Looked at by me, in both themes at 1280 and 390 px: the typical page, the empty page, a page with one
  skill and no notes, a row hovered and a row open, a pressed filter button, the page at 1000 px, and one
  frame in the middle of the drop-in. On the blue bar a cube gets an outline in the bar's text colour;
  without it the blue cube of the light theme would sink into the bar.

## What this did not show

Chrome on Linux only. Not Windows, Safari or Firefox. The PowerShell fallback fills the same template and
was not run. Whether the page now looks right next to the README is for the owner to say.
