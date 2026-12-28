# "Your Agent": the texts for the release (row 136)

Two commits. The first changes display text only. The second changes the welcome and one refusal of the notes page, which the model repeats to the user: it goes out only after a test with a real model has shown that they are repeated word for word. Until then leave the second commit, and the part marked with it below, out of the release.

## The line at the top of the changelog entry

- The notes page, the plugin's description and the guides now say "your agent" where they said "Claude".

## The section

### "Your Agent" instead of "Claude"
- **What changes.** The notes page is called "What Your Agent has learned", and what you did not say yourself stands under "Your Agent". The plugin's description, the front page, the guides and their pictures say "your agent" too.
- **What stays.** "Claude Code" where it is a fact: the install steps, what works only there, and the results of tests, because those ran with Claude. In your notes files the mark is still `found by Claude`, so nothing in them changes. What the plugin tells the model is the same.
- **On a narrow phone** (up to 400 pixels) the filter buttons of the notes page no longer show their small wires, and under 350 pixels they may take two lines.
- **The evidence.** No experiment: only words that people read have changed, approved by the owner. The checks of the notes page in a browser pass.
- **Not tested:** people were not asked whether they understand "Your Agent".

## Only with the second commit

- The welcome after an install says "what you teach your agent". When the notes page may not change a file that belongs to the team, the reply says "Ask your agent to change it."
- **The evidence:** to be written from the test with a real model.
