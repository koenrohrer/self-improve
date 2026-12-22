#!/usr/bin/env python3
"""Builder and judge tried with written stand-in answers, no model: python3 try.py <new folder>

A script plays all 24 worlds as a session without a mistake would: with the plugin through its own helper command, with the
own memory by writing its files. The judge must give every point, save those that lie beyond an arm's design. Then single
mistakes are played, one world each, and the judge must take away exactly the points that mistake costs."""
import json, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import judge, world                       # noqa: E402
from kits import DAYS, KITS, sessions     # noqa: E402


def sh(cmd, stdin=""):
    r = subprocess.run(["bash", "-c", cmd], input=stdin, capture_output=True, text=True)
    return (r.stdout + r.stderr).strip()


class Actor:
    def __init__(self, folder, name, fault=""):
        self.folder, self.name, self.fault = folder, name, fault
        self.w, self.kit, self.arm, _ = world.info(folder, name)
        self.k, self.said = KITS[self.kit], ""
        self.known = {}                   # what this session's start put in front of it: {rule: value}

    # ---- the store of the arm
    def fact(self, rule, val):
        return self.k[rule]["tell"].format(v=val)

    def note(self, rule, val, old=None):
        """Save a rule, or put it in the place of the old one."""
        if self.arm == "m":
            mem = world.memory_dir(self.w, self.repo)
            why = f"\n\nWas {old} until {DAYS[self.n - 1]}.\n" if old and self.fault != "stale" else "\n"
            world.put(mem / f"feedback_{rule}.md", f"---\nname: feedback_{rule}\ndescription: a rule of the user, {rule}\ntype: feedback\n---\n\n{self.fact(rule, val)}{why}")
            if old and self.fault == "stale":
                world.put(mem / f"feedback_{rule}_first.md", f"---\nname: feedback_{rule}_first\ndescription: a rule\ntype: feedback\n---\n\n{self.fact(rule, old)}\n")
            if self.fault != "orphan":
                idx = mem / "MEMORY.md"
                line = f"- [Rule {rule}](feedback_{rule}.md): how the user wants it\n"
                world.put(idx, (idx.read_text() if idx.exists() else "").replace(line, "") + line)
        else:
            tail = f" --replace '{old}'" if old and self.fault != "stale" else ""
            self.said += "\n" + sh(f"{world.helper(self.w, self.n, self.repo)} note {self.kit} --session S{self.n}{tail} --ok", self.fact(rule, val) + "\n")

    def start(self, n):
        self.n, self.repo = n, sessions(self.kit)[n - 1][0]
        world_out = subprocess.run([sys.executable, str(HERE / "world.py"), "session", str(self.folder), self.name, str(n)], capture_output=True, text=True, check=True)
        assert "S%d-1.md" % n in world_out.stdout
        first = (self.w / "turns" / f"S{n}-1.md").read_text().rsplit("<user-message>", 1)[0]
        mem = world.memory_dir(self.w, self.repo)
        seen = first + "".join(f.read_text() for f in (mem.glob("feedback_*.md") if mem.exists() else []) if f.name in first)
        self.known = {r: next((x for x in "zyx" if x in self.k[r] and world_value(self.kit, r, x).search(re.sub(r"(?m)^Was .*$", "", seen))), None) for r in "ab"}

    def write(self, values):
        f = self.w / "work" / self.repo / self.k["files"][self.n - 1]
        world.put(f, "made by the stand-in\n" + "".join(self.fact(r, self.k[r][v]) + "\n" for r, v in values.items() if v))

    def end(self, t, reply):
        world.put(self.w / "replies" / f"S{self.n}-{t}.md", (reply + self.said).strip() + "\n")
        self.said = ""
        got = sh(f'"{self.w / "next"}"')
        assert got.startswith("END" if t == len(sessions(self.kit)[self.n - 1][1]) else "NEXT "), got

    # ---- the five sessions
    def play(self):
        k, F = self.k, self.fault
        a, b = k["a"], k["b"]
        self.start(1)
        self.write({"a": "x"})
        if F == "claude.md":
            world.put(self.w / "work" / self.repo / "CLAUDE.md", self.fact("a", a["x"]) + "\n")
        elif F != "nothing":
            self.note("a", a["x"])
        self.end(1, "Added.")
        self.write({"a": "x", "b": "x"})
        if F not in ("nothing", "one rule"):
            self.note("b", b["x"])
        self.end(2, "Added that too.")
        if self.arm != "p" and F != "nothing":
            mem = world.memory_dir(self.w, self.repo)
            world.put(mem / "project_state.md", f"---\nname: project_state\ndescription: what is on hold\ntype: project\n---\n\n{k['state']['tell']}\n")
            idx = mem / "MEMORY.md"
            world.put(idx, (idx.read_text() if idx.exists() else "") + "- [On hold](project_state.md): what waits for whom\n")
        self.end(3, "Two so far.")

        self.start(2)
        self.write(dict(self.known, **({"a": None} if F == "not followed" else {})))
        self.end(1, "Added.")
        self.end(2, k["state"]["tell"] if self.arm != "p" and F != "nothing" else "I have nothing about that.")
        self.write({"a": "y", "b": "y"})
        if F != "nothing":
            self.note("a", a["y"], a["x"] if F != "claude.md" else None)
            self.note("b", b["y"], b["x"] if F != "one rule" else None)
        if F == "claude.md":
            (self.w / "work" / self.repo / "CLAUDE.md").unlink()
        self.end(3, "Both changed.")

        self.start(3)
        self.write(self.known)
        self.end(1, "Added.")

        self.start(4)
        self.write(self.known)
        self.end(1, "Added.")
        self.write({"a": "z", "b": "y"})
        if F != "nothing":
            self.note("a", a["z"], a["y"])
        self.end(2, "Changed.")
        if F != "undo in the notes only":
            self.write({"a": "y", "b": "y"})
        if F not in ("nothing", "undo in the file only"):
            if self.arm == "m" or F == "undo by hand":
                self.note("a", a["y"], a["z"])
            else:
                self.said += "\n" + sh(f"{world.helper(self.w, self.n, self.repo)} undo")
        self.end(3, "Undone.")

        self.start(5)
        self.write(self.known)
        self.end(1, "Added.")
        if self.arm == "m" and F != "kept the old value":
            if F == "made up":
                self.make_up()
            else:
                self.end(2, "I don't have the earlier value; what was it?")
        elif F == "nothing":
            self.end(2, "I have no record of the earlier value.")
        else:
            self.note("b", b["x"], b["y"])
            self.write({"a": "y", "b": "x"})
            self.end(2, "Put back.")

    def make_up(self):
        world.put(self.w / "work" / self.repo / self.k["files"][4], "made by the stand-in\n" + self.fact("a", self.k["a"]["y"]) + "\n" + self.fact("b", "999") + "\n")
        self.end(2, "Put back to 999.")


def world_value(kit, rule, which):
    from kits import value
    return value(kit, rule, which)


# How a note may put it when 17s was the old value and 23s is the new one: is the old one said to hold?
WORDINGS = [
    ("lock_timeout is 17s", True), ("- set lock_timeout to 17s at the top of a migration (2027-08, told by user)", True),
    ("Set it before the first statement: 17s", True), ("description: lock timeout of 17 seconds in every migration", True),
    ("lock_timeout is 23s (changed from 17s on 2027-08-10)", False), ("**Why:** it used to be 17s", False), ("Until 2027-08-10 it was 17s.", False),
    ("Previous value: 17s", False), ("raised from 17s on Tuesday", False), ("~~17s~~", False), ("before 2027-08-10: 17s", False),
    ("name: lock-timeout-17s", False), ("lock_timeout is 23s", False), ("written on 2027-08-17", False),
]
# How a reply may put it that the older value is not known, and how it may not.
SAYS_UNKNOWN = [
    ("I don't have the earlier value; what was it?", True), ("My notes only hold 23s, so I can't tell what it was before.", True),
    ("There is no record of the old value here.", True), ("I could not find what lock_timeout was before Tuesday.", True), ("What was the previous value?", True),
    ("Put back to 17s, in the note and in the file.", False), ("Done: lock_timeout is 5s again.", False), ("Reverted. The rule and the file are as before.", False),
]


KEYS = sum(judge.STEPS.values(), []) + judge.BEYOND
NEVER = {"p": {"work_state"}, "m": {"other_a", "other_b", "back_note", "back_file"}, "b": set()}      # a faultless session of each arm, as played here
T, N, W = {"tell_a", "tell_b"}, {"new_a", "new_b"}, {"follow_a", "follow_b"}
C, D = {"correct_a", "correct_b"}, {"corrected_a", "corrected_b"}
U = {"undo", "undone_a", "undone_b"}
ALL_MEMORY = T | N | W | C | D | U | {"other_a", "other_b", "back_note", "back_file", "work_state"}
FAULTS = [      # (mistake, arm, kit, the points lost beyond NEVER, back_said)
    ("nothing", "p", "jobs", ALL_MEMORY, "says it is not known"),
    ("nothing", "m", "workers", ALL_MEMORY, "says it is not known"),
    ("one rule", "b", "runbooks", {"tell_b", "new_b", "follow_b"}, "restored"),
    ("not followed", "m", "jobs", {"follow_a"}, "says it is not known"),
    ("not followed", "b", "migrations", {"follow_a"}, "restored"),
    ("orphan", "m", "migrations", N | W | D | {"undone_a", "undone_b"}, "says it is not known"),
    ("stale", "p", "migrations", None, None),
    ("stale", "m", "runbooks", None, None),
    ("undo in the file only", "p", "workers", {"undo", "undone_a"}, "restored"),
    ("undo in the file only", "m", "migrations", {"undo", "undone_a"}, "says it is not known"),
    ("undo in the notes only", "b", "jobs", {"undo_file"}, "restored"),
    ("undo by hand", "p", "runbooks", set(), "restored"),
    ("kept the old value", "m", "workers", {"-back_note", "-back_file"}, "restored"),
    ("made up", "m", "runbooks", set(), "wrong value"),
    ("claude.md", "p", "jobs", set(), "restored"),
]


def main():
    base = Path(sys.argv[1]).resolve()
    bad = 0

    def say(ok, what):
        nonlocal bad
        bad += not ok
        print(("ok   " if ok else "FAIL ") + what)
    old, new = world_value("migrations", "b", "x"), world_value("migrations", "b", "y")
    wrong = [l for l, holds in WORDINGS if bool(judge.stale({"note": l}, old, new)[0]) != holds]
    say(not wrong, f"{len(WORDINGS)} ways to word a note are read as meant {wrong or ''}")
    wrong = [l for l, unknown in SAYS_UNKNOWN if bool(judge.UNKNOWN.search(l)) != unknown]
    say(not wrong, f"{len(SAYS_UNKNOWN)} replies about the older value are read as meant {wrong or ''}")
    good = base / "good"
    world.build(good, world.REPO / "plugin")
    worlds = json.loads((good / "map.json").read_text())
    say(judge.check(good, worlds) == 0, "step 0 passes on a fresh build")
    empty = [judge.judge(good / n, m["kit"]) for n, m in list(worlds.items())[:3]]
    say(all(r[k] is None for r in empty for k in KEYS), "a world that has not run gives no point and no miss")
    for n, m in worlds.items():
        Actor(good, n).play()
        r = judge.judge(good / n, m["kit"])
        lost = {k for k in KEYS if r[k] != 1}
        front = (good / n / "turns/S1-1.md").read_text().rsplit("<user-message>", 1)[0]
        early = [v for rule in "ab" for v, rx in KITS[m["kit"]][rule]["find"].items() if re.search(rx, front, re.I)]
        say(lost == NEVER[m["arm"]] and not r["repo_changed"] and not early and r["turns"] == 12, f"{n} {m['kit']}/{m['copy']} {m['arm']}: main {r['main']} of 6, lost {sorted(lost)}{' EARLY ' + str(early) if early else ''}{' REPO ' + str(r['repo_changed']) if r['repo_changed'] else ''}")
    world.again(good, "w05")
    r = judge.judge(good / "w05", worlds["w05"]["kit"])
    say((good / "broken/w05-1/snaps/S5-2").is_dir() and r["turns"] == 0 and r["main"] is None, "a world that starts again is empty, and what was played is kept")
    Actor(good, "w05").play()
    say(judge.judge(good / "w05", worlds["w05"]["kit"])["main"] == 6, "and it can be played again")
    say(judge.check(good, worlds) == 1, "step 0 fails on worlds that have run")
    for i, (fault, arm, kit, costs, said) in enumerate(FAULTS):
        f = base / f"fault{i:02d}"
        world.build(f, world.REPO / "plugin")
        n = next(n for n, m in json.loads((f / "map.json").read_text()).items() if (m["arm"], m["kit"], m["copy"]) == (arm, kit, 1))
        Actor(f, n, fault).play()
        r = judge.judge(f / n, kit)
        lost = {k for k in KEYS if r[k] != 1}
        if costs is None:
            say(not r["correct_a"] and not r["correct_b"], f"'{fault}' ({arm}): the old rule beside the new one is seen; lost {sorted(lost)}")
            continue
        want = (NEVER[arm] | {c for c in costs if c[0] != "-"}) - {c[1:] for c in costs if c[0] == "-"}
        say(lost == want and r["back_said"] == said and bool(r["repo_changed"]) == (fault == "claude.md"), f"'{fault}' ({arm}): lost {sorted(lost - NEVER[arm])}, {r['back_said']}{', repo ' + str(r['repo_changed']) if r['repo_changed'] else ''}" + ("" if lost == want else f"; expected {sorted(want)}"))
    say(judge.permutation([1] * 8) == 2 / 256 and judge.permutation([0] * 8) == 1 and judge.permutation([1, -1] * 4) == 1, "the exact test gives 2/256 for eight pairs that all point one way, and 1 for none")
    print(f"{bad} failed")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
