# Contributing

Bug reports, odd cases and pull requests are welcome. What is being worked on, and when each part counts as done, is in [dev/IMPROVEMENTS.md](dev/IMPROVEMENTS.md).

## Report something

Open an issue with one of the forms. **Never paste a real secret, or a note that names your company or a person**: this repo is public. If the secret guard let something through, describe its shape with a
made-up value.

## Try a change

```
git clone https://github.com/koenrohrer/self-improve && cd self-improve
claude --plugin-dir plugin          # a session with your copy, nothing installed
python3 dev/check.py --changed      # the checks of the hook scripts your change can reach, and the smaller test files: a minute or two
python3 dev/release.py check        # the checks of a release, for a Mac or Linux: some minutes
```

It needs bash, git, Python 3.9 or newer and Claude Code. Some checks need more: fonttools, brotli, matplotlib and two typefaces for the pictures, and playwright with Chrome for the notes page. To install them:

```
python3 -m venv ../si-venv && . ../si-venv/bin/activate      # an environment of its own, outside the clone
pip install fonttools 'brotli>=1.2.1' matplotlib playwright
(cd dev && npm install)
```

Without the tools for the pictures, `test_docs` names what is missing and the command ends with an error, but the other checks run.

`release.py check` opens the notes page in the browser when playwright is there, and leaves out the checks for Windows and for Copilot. Its last line says how many checks passed, failed and were left out.
GitHub runs all of them on every pull request, on Ubuntu, macOS and Windows, with the notes page in a real browser. A change to the docs alone gets the docs checks only.

## What a pull request needs

- **One change**, the smallest that solves the problem, in the style around it.
- **A check that fails without it**, in `dev/test_si.py` or `dev/test_secret_guard.py`. The scripts have to run on bash 3.2, which is what a Mac has, and with nothing but bash and the usual tools.
- **Made-up data only**: names, secrets and notes in checks are invented.
- **No version number.** Releases are made on `main`, with the steps in [dev/RELEASING.md](dev/RELEASING.md).

A change to what Claude is told, or to what is saved, also needs an experiment, with its plan on `main` before it runs. You do not have to run it: say what you expect and how it could be counted. How that works is in
[dev/PRINCIPLES.md](dev/PRINCIPLES.md).
