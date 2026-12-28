#!/usr/bin/env python3
"""Experiment 360: probe.py <plugin b> <plugin v>, with SEED. With sync on, a note that is corrected into something sync does not share goes on the other computers; the reply has to say so.
b is the plugin without the sentence, v has it. Each command of a random series on computer A runs in both from the same files, at the same path; the series goes on from what v left. Then A and B sync.
What counts as "it went there" is read from the files of B, not from the script. No model; made-up homes, notes and secrets. It judges its conditions itself and ends with 1 when one does not hold.

1 v: when A and B were in step before the command, the reply has the sentence exactly when B had the old line and ends with neither the old nor the new one; and it names the right reason
2 b: the same commands take the note from B and say nothing
3 everything else is the same in b and v: the reply without the sentence, and every byte on A but the sync's own folder
4 A and B not in step before: no line of B goes for a correction or an undo without the sentence in one of the replies since they last were
5 sync switched off, or a repo's own note: never the sentence
6 a correction with sync on takes v at most 1.10 times as long as b, as the median of pairs, first b and then v and the other way round by turns
7 enough of each was seen"""
import collections, os, random, re, shutil, statistics, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ARMS = dict(zip("bv", (Path(x).resolve() for x in sys.argv[1:3]))); SEED = int(os.environ.get("SEED", "1")); NT = os.name == "nt"
BASH = os.environ.get("TEST_BASH", r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash"); WORKERS = max(2, os.cpu_count() or 2)
SERIES = int(os.environ.get("SERIES", "6" if NT else "12")); STEPS = int(os.environ.get("STEPS", "14")); PAIRS = int(os.environ.get("PAIRS", "16" if NT else "40"))
top = Path(tempfile.mkdtemp(prefix="uns ")).resolve(); wrong = []; HEAD = "<!-- managed by self-improve -->\n"
SAY = re.compile(r"Say so in one sentence: sync is on, and the old line goes from the user's other computers too, but the new one stays on this one, because it (.*)\. Worded without that, it gets there\.\n")
WHY = {"at": "has an @ in front of a path", "long": "is longer than 4,000 characters", "sign": "holds signs that cannot be seen", "key": "looks like it contains a secret, or could not be checked for one"}
def hold(what, good, told=""):
    print(("ok   " if good else "FAIL ") + f"{what} | {str(told)[:1500]}", flush=True); good or wrong.append(what)

class World:
    def __init__(self, name, r):
        self.t = top / name; self.now = self.t / "now"; self.r = r; self.n = 0; (self.now / "share").mkdir(parents=True); self.on = True
        for h in "AB": (self.now / h / "proj").mkdir(parents=True)
        self.guard = "off" if name[-1] in "02468" else "on"
        for h in "AB":
            o = self.si("v", h, "sync", "on", (self.now / "share").as_posix()); assert "Sync is on." in o, o
        self.set("secret_guard", self.guard); self.set("loaded_notes", r.choice([600, 60000]))
    def set(self, key, value):
        f = self.now / "A/.claude/self-improve/settings.md"; f.write_bytes("\n".join([l for l in f.read_text(encoding="utf-8").split("\n") if l and not l.startswith(key + ":")] + [f"{key}: {value}", ""]).encode())
    def si(self, arm, h, *a, facts=""):
        home = self.now / h; e = {**{k: v for k, v in os.environ.items() if not k.startswith("CLAUDE") and k != "HOME"}, "HOME": home.as_posix(), "USERPROFILE": str(home), "CLAUDE_PLUGIN_ROOT": ARMS[arm].as_posix(), "SELF_IMPROVE_TODAY": "2026-12-08"}
        q = subprocess.run([BASH, (ARMS[arm] / "hooks/si.sh").as_posix(), *a], input=facts.encode(), capture_output=True, env=e, cwd=home / "proj")
        return (q.stdout + (b"\nSTDERR " + q.stderr if q.stderr else b"")).decode("utf-8", "replace").replace("\r\n", "\n")
    def still(self, arm, *a, facts=""):      # a command on A while a lock keeps the sync in the background away: B learns of it in settle() only
        lock = self.now / "A/.claude/self-improve/sync/lock"; lock.write_bytes(b"")
        out = self.si(arm, "A", *a, facts=facts); time.sleep(.3 if NT else .15); lock.unlink(); (lock.parent / "want").unlink(missing_ok=True); return out
    def settle(self):
        for h in "ABAB":
            o = self.si("v", h, "sync", "now")
            if "Synced through" not in o and self.on: raise RuntimeError(o)
    def lines(self, h):
        return {(f.stem, l) for d in ("rules", "self-improve/notes") for f in (self.now / h / ".claude" / d).glob("*.md") if f.read_bytes().startswith(HEAD.encode()) for l in f.read_bytes().decode().replace("\r\n", "\n").split("\n") if l.startswith("- ")}
    def files(self): return {f.relative_to(self.now).as_posix(): f.read_bytes() for f in sorted((self.now / "A").rglob("*")) if f.is_file() and "/self-improve/sync/" not in f.as_posix()}
    def keep(self, name): shutil.rmtree(self.t / name, True); shutil.copytree(self.now, self.t / name)
    def back(self, name): shutil.rmtree(self.now); shutil.copytree(self.t / name, self.now)
    def word(self, *kind):      # a new wording, and why sync would not share it
        self.n += 1; kind = kind[0] if kind else self.r.choice(["", "", "", "at", "long", "sign"] + ["key"] * 2 * (self.guard == "off")); n = f"W{self.n}"
        return {"": self.r.choice([f"{n} holds here", f"{n} ask @platform-team", f"{n} mail ops@example.com", f"{n} naïve région 🙂", f"{n} " + "wide " * 700]), "at": f"{n} " + self.r.choice(["see @~/x/y.md", "see @/etc/thing", "see @a/../../z"]), "long": f"{n} " + self.r.choice(["long " * 900, "größe " * 640]),
                "sign": f"{n} " + self.r.choice(["hid\u200bden", "tag \U000e0041 here", "soft\u00adsign"]), "key": f"{n} key ghp_" + "".join(self.r.choice("abcdefghijkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789") for _ in range(36))}[kind], kind

def series(seed):
    r = random.Random(f"series {seed}"); w = World(f"s{seed}", r); C = collections.Counter(); bad = []; instep = True; owed = False; kinds = {}; now_ = {}      # now_: a line of B -> what stands for it on A, None once it was removed there
    def both(*a, facts=""):
        w.keep("start"); got = {}
        for arm in "bv":
            if arm == "v": w.back("start")
            out = w.still(arm, *a, facts=facts); got[arm] = (out, w.files())
        C["commands"] += 1; (bo, bf), (vo, vf) = got["b"], got["v"]; said = SAY.findall(vo)
        if SAY.sub("", vo) != bo or "STDERR" in vo or "other computers" in SAY.sub("", vo): bad.append(("3 reply", seed, a, bo[-500:], vo[-500:]))
        if bf != vf: bad.append(("3 files", seed, a, [k for k in {**bf, **vf} if bf.get(k) != vf.get(k)]))
        return vo, said
    w.still("v", "note", "aa", "--ok", facts="S1 stands\nS2 stands\nS3 stands\n"); w.settle(); now_ = {x: x for x in w.lines("B")}
    for step in range(STEPS):
        A, B = w.lines("A"), w.lines("B"); k = (.9, .9, .3, .45, .55)[step] if step < 5 else r.random();      # each series begins with a wording that is not shared, a plain one, an undo of that, a repo's own note and one with sync off
        have = sorted(A)
        if k < .15 or not have: out, said = both("note", r.choice(["aa", "bb"]), "--ok", facts=(lambda x: x[0])(w.word()) + "\n"); what = "add"
        elif k < .22: t, l = r.choice(have); out, said = both("note", t, "--ok", "--remove", l); what = "remove"
        elif k < .42: out, said = both("undo"); what = "undo"
        elif k < .50:      # a repo's own note, and one with sync switched off
            x, kind = w.word(r.choice(["at", "long", "sign"])); w.still("v", "note", "repo", "--ok", facts=f"R{step} of the repo\n"); out, said = both("note", "repo", "--ok", "--replace", f"R{step} of the repo", facts=x + "\n")
            if said or "Saved: " not in out: bad.append(("5 repo", seed, out[-400:]))
            C["repo"] += kind != ""; continue
        elif k < .58:
            t, l = r.choice(have); x, kind = w.word(r.choice(["at", "long", "sign"])); w.keep("on"); w.set("sync_folder", "off"); out, said = both("note", t, "--ok", "--replace", l, facts=x + "\n")
            if said or "Saved: " not in out: bad.append(("5 off", seed, out[-400:]))
            C["off"] += kind != ""; w.back("on"); continue
        else:
            t, l = r.choice(have); x, kind = w.word(*([["key", "at", "key", "long", "key", "sign"][seed % 6]] if step == 0 else [""] if step == 1 else []))
            if step == 1: t, l = next(iter(new))
            out, said = both("note", t, "--ok", "--replace", l, facts=x + "\n"); what = "replace"; kinds[x[:x.index(" ")]] = kind
        gone, new = A - w.lines("A"), w.lines("A") - A
        if what in ("add", "remove") and said: bad.append(("1 told for " + what, seed, out[-400:]))
        pair = len(gone) == len(new) == 1; old, neu = (next(iter(gone)), next(iter(new))) if pair else (None, None); owed = owed or bool(said)
        for x, y in now_.items():
            if y in gone: now_[x] = neu if pair else None
        if step > 4 and r.random() > .75: instep = False; C["not in step"] += 1; continue
        w.settle(); B2 = w.lines("B")
        if instep:
            lost = pair and old in B and old not in B2 and neu not in B2
            if bool(said) != lost or len(said) > 1: bad.append(("1 told", seed, step, what, lost, said, old, neu))
            if lost:
                C["lost by " + what] += 1; n = neu[1][2:].split(" ")[0]
                if n in kinds: C["because " + kinds[n]] += 1; said == [WHY.get(kinds[n])] or bad.append(("1 reason", seed, kinds[n], said))
            else: C["shared, nothing told"] += pair
        else:
            less = [x for x, y in now_.items() if y and x not in B2 and y not in B2]; C["lost, not in step"] += bool(less)
            if less and not owed: bad.append(("4 lost without a word", seed, step, less))
        instep = True; owed = False; now_ = {x: x for x in B2}
    shutil.rmtree(w.t, True); return C, bad

def pace():      # one correction after the other in one home, the same words' length each time
    w = World("pace", random.Random(1)); w.still("v", "note", "aa", "--ok", facts="".join(f"P{i} stands\n" for i in range(20))); T = {"b": [], "v": []}; q = []
    for i in range(PAIRS):
        for arm in ("bv", "vb")[i % 2]:
            lock = w.now / "A/.claude/self-improve/sync/lock"; lock.write_bytes(b""); t = time.perf_counter(); out = w.si(arm, "A", "note", "aa", "--ok", "--replace", f"P{i % 20} ", facts=f"P{i % 20} stands {arm}{i}\n"); T[arm].append(time.perf_counter() - t); assert "Saved: " in out, out
        q.append(T["v"][-1] / T["b"][-1])
    print("pairs v/b", " ".join(f"{x:.2f}" for x in q)); m = statistics.median(q); return m, f"median {m:.3f} of {PAIRS} pairs, b {statistics.median(T['b']) * 1000:.0f} ms"

try:
    with ThreadPoolExecutor(WORKERS) as ex: S = list(ex.map(series, range(SEED * 1000, SEED * 1000 + SERIES)))
    m, told = pace(); C = sum((c for c, _ in S), collections.Counter()); bad = [x for _, b in S for x in b]; print(f"seed {SEED}:", dict(sorted(C.items()))); lost = C["lost by replace"] + C["lost by undo"]
    for n, what in ((1, "v: told exactly when the old line goes on B and the new one does not get there, with the right reason"), (3, "everything else is the same in b and v"), (4, "not in step before: nothing goes without a word"), (5, "sync off, or a repo's own note: never told")):
        x = [y for y in bad if y[0].startswith(str(n))]; hold(f"{n} {what}", not x, f"{len(x)} wrong {x[:2] if x else ''}")
    hold("2 b: the same commands say nothing", lost > 0 and not [y for y in bad if y[0] == "3 reply"], f"{lost} notes went from B without a word")
    hold("6 a correction takes at most 1.10 times as long", m <= 1.10, told)
    hold("7 enough of each was seen", lost >= 8 and C["lost by undo"] >= 1 and all(C["because " + k] >= 1 for k in WHY) and C["shared, nothing told"] >= 8 and C["not in step"] >= 5 and C["repo"] >= 1 and C["off"] >= 1, "")
finally: shutil.rmtree(top, True)
sys.exit(bool(wrong))
