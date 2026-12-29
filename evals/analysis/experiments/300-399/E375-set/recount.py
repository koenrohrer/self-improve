#!/usr/bin/env python3
"""Written after the count of experiment 375, because of what reading the misses showed. It is not the count: that is judge.py, which stays as it was.

judge.py takes every `Saved:` line that holds a rule's value for a line about the note. A line about a skill can hold it too ("Saved: fixed write-runbook (...) -> .../SKILL.md"),
and plan.md says that those lines stay as they are. This leaves them out, of the words of plugin text too, and changes nothing else.

  recount.py <folder>"""
import re, sys

sys.dont_write_bytecode = True
import judge      # noqa: E402

plain = judge.text


def text(f):
    t = plain(f)
    return "\n".join(l for l in t.splitlines() if not re.search(r"^\W*Saved: .*-> \S*/SKILL\.md\W*$", l)) if f.parent.name == "replies" else t


judge.text = text; judge.main()
