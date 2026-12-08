---
name: settings
description: >
  This skill should be used when the user asks to "switch self-improve to ask mode",
  "go back to auto mode", "set the notes cap to 40", "turn off the page refresh",
  "show self-improve settings", "reset self-improve settings", or runs
  /self-improve:settings. It shows or changes the three self-improve settings (mode,
  cap, page_refresh) in one small file in the user's personal folder.
metadata:
  version: "0.2.4"
---

# Settings

Show or change how the self-improve plugin saves. Settings live in one file, `~/.claude/self-improve/settings.md` (on Windows, `%USERPROFILE%\.claude\self-improve\settings.md`), as plain `key: value` lines. A missing file or a missing key means the default.

| Key | Values | Default | Effect |
|---|---|---|---|
| `mode` | `auto`, `ask` | `auto` | `auto` saves without asking. `ask` shows each change and waits for the user's OK before writing. |
| `cap` | whole number, 5 or more | `30` | Most fact lines allowed in one notes file. |
| `page_refresh` | `on`, `off` | `on` | Rebuild an existing notes page quietly after each save. |

## Show

Read the file if it exists and print the three values on one line, marking each one that is a default. If there is no file, say "defaults" and list them. Change nothing.

## Change

1. Check the value against the table. If it is not valid, write nothing and say what is allowed in one line.
2. Create the `~/.claude/self-improve/` folder if it is missing.
3. If the file does not exist, create it with all three keys, one per line, using the defaults for the keys the user did not mention:

```
mode: auto
cap: 30
page_refresh: on
```

4. If the file exists, change only the line for that key, or add the line if the key is absent. Leave every other line as it is.
5. Confirm in one line: `Settings: <key> <new value> (was <old value>) -> <file>`.

A settings request is a direct instruction, so write it straight away in either mode. "Reset" means writing the three default lines; do not delete the file.

## Notes

- The new value applies at once, for the rest of this session and every later one.
- Lowering `cap` removes nothing by itself. If a notes file is now over the cap, say so in the same line and mention the notes-cleanup skill.
- A cap above 60 is allowed, but mention once that every notes file loads in every session.
- A line in the file with an unknown key or an invalid value is ignored and the default is used; point it out when showing settings.
