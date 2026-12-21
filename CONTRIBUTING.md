# Contributing

Bug reports, odd cases and pull requests are welcome. What is being worked on, and when each part counts as done, is in [dev/IMPROVEMENTS.md](dev/IMPROVEMENTS.md).

## Report something

Open an issue with one of the forms. **Never paste a real secret, or a note that names your company or a person**: this repo is public. If the secret guard let something through, describe its shape with a
made-up value.

## Try a change

```
git clone https://github.com/koenrohrer/self-improve && cd self-improve
claude --plugin-dir plugin          # a session with your copy, nothing installed
python3 dev/check.py --changed      # only the checks your change can reach, in seconds
python3 dev/release.py check        # every check at the same time, about half a minute
```

It needs bash, git, Python 3.9 or newer and Claude Code. The README's pictures are checked too: `pip install fonttools brotli matplotlib`, and `npm install` in `dev`. Without those, that one check fails and the rest
runs. GitHub runs everything on every pull request, on Ubuntu and macOS, and the notes page in a real browser.

## What a pull request needs

- **One change**, the smallest that solves the problem, in the style around it.
- **A check that fails without it**, in `dev/test_si.py` or `dev/test_secret_guard.py`. The scripts have to run on bash 3.2, which is what a Mac has, and with nothing but bash and the usual tools.
- **Made-up data only**: names, secrets and notes in checks are invented.
- **No version number.** Releases are made on `main`, with the steps in [dev/RELEASING.md](dev/RELEASING.md).

A change to what Claude is told, or to what is saved, also needs an experiment, with its plan on `main` before it runs. You do not have to run it: say what you expect and how it could be counted. How that works is in
[dev/PRINCIPLES.md](dev/PRINCIPLES.md).
