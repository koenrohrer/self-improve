# A path, an option or an earlier argument says nothing about the key behind it (draft, for a later version)

Written on 2026-12-25. No experiment number, no conditions and no trial yet. `paths.patch` applies to `56e33f97` (experiment 293).

## What is left after experiment 293

293 closes the gap for "id", "ids", "uuid" and "guid" in a path. Still let through, seen in bash with made-up values:

- **Another word of the rules in a path, and a text with "for" or "of":** `Set-Content '/x/build.md' 'use this for the gateway token: ...'`. Seen with "build", "ticket", "ref" and "hash"; the list `OTHER` in `modifier_of_other` has some 60 such words, "file", "release", "vault" and "project" among them.
- **A folder with blanks in its name:** `Set-Content '/x/my id 9/a.md' 'token: ...'`, and with "build" and a text with "for".

## The patch

`about_other` stands in front of `modifier_of_other` at its four places. When that rule would let a value pass, it is asked once more without the paths, file names, options and closed arguments in front of the name; only if it still says so does the value pass. So it can only let less through. 19 added lines in bash; too many for 0.2.136, which is why it waits.

## Seen so far

On `56e33f97` with the patch, in bash on a Mac: all of the above are stopped, nine commands, one try each. The guard's own checks pass, 414 of 414.

## Not measured

- PowerShell: `win/find-secret.ps1` has no such change yet. With the patch alone the two guards would differ.
- Harmless texts: the kept ones, the lines of this repo, sentences about tickets, builds and hashes that name a path, and CredData. The doubtful ones are sentences whose only word for what the value is stands in the path or the address: "See /tickets/ for the token rotation: ...".
- Time, on a note, on lines that reach the rule, and on the 200 KB texts of experiment 281.
- GitHub's machines, Windows and Linux.
- The words of `OTHER` beyond the four above, and paths of other forms, such as one with an apostrophe in it.

The probe, the judge and the control of `dev/drafts/id-in-path/` can be used again with other words.
