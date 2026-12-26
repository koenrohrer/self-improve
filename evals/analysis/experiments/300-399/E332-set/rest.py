#!/usr/bin/env python3
"""Experiment 332: rest.py <plugin without the repairs of 328> <plugin v>, with SEED. The probe of 328 as it is, with its worktree part, but for one rule:
a note taught in a worktree has to outlive it only where the main folder's CLAUDE.local.md had text in it before the save."""
from pathlib import Path
at = Path(__file__).resolve().parents[1] / "lost-notes/probe.py"; text = at.read_text(encoding="utf-8")
def swap(old, new):
    global text; assert text.count(old) == 1, f"328's probe has changed: {old}"; text = text.replace(old, new)
swap("if TREES and tree and DID.search(out)", "if TREES and tree and had and DID.search(out)")
swap('        order = "rv" if', '        own = w.repo / "CLAUDE.local.md"; had = own.exists() and bool(own.read_bytes().strip())\n        order = "rv" if')
__file__ = str(at); exec(compile(text, str(at), "exec"))
