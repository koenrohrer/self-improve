#!/usr/bin/env python3
"""Tests for hooks/lib/stale.sh, the notes that may be out of date. Run: python3 dev/test_stale.py
Dates in the words people use, and planted notes in throwaway repos (dev/planted/, see its README): what the script has to name, and what it must leave alone."""
import json, random, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import planted
from test_track import Box, MARK, PLUGIN, WORDS, ok, report
OVER = ["Use the backup VPN until 2026-10-15",
         "The Berlin office is closed through October 31",
         "Marta stands in for Jonas from October 5 to November 13, 2026",
         "The migration window runs from 2026-11-02 to 2026-11-06, no schema changes then",
         "Freeze on the pricing tables until the end of November",
         "The trial license of the diagram tool expires on Nov 30",
         "The discount code for partners is valid until 1 December 2026",
         "Only for October 2026: weekly numbers go to the interim lead",
         "For the rest of October send invoices to the shared inbox",
         "The old login page stays online till mid November 2026",
         "Interim rule for Q4 2025 and Q1 2026, ends 31 March 2026",
         "Mira is on parental leave until December 1st",
         "Keep the feature flag new_checkout on until the 12th of October",
         "The temporary parking permits end on October 20",
         "Through the end of Q3 2026 all travel needs a second approval",
         "Pilot with the Leeds team, ends November 27, 2026"]
HOLDS = ["The contract with the hoster runs until 2027-06-30",
         "Jonas is on leave until January 15",
         "Since 2026-03-01 every invoice has a reference number",
         "The office was in Hamburg until October 2025, now it is in Kiel",
         "Deploys are blocked until the smoke test passes",
         "Tickets stay open until the customer confirms",
         "Reports cover the month through the last working day",
         "The fiscal year ends on January 31",
         "Numbers before 2025-07-01 come from the old system",
         "The certificate was renewed on 2026-08-02",
         "Keep logs of 2026-09 for the audit",
         "The parser stops at the end of the line",
         "In October 2025 we moved to the new warehouse",
         "Q4 planning starts in the first week of September",
         "The freeze every December runs from the 20th to New Year",
         "Version 12.1 is supported until December 2027",
         "Interns start every year in October and stay from October 1 to November 30",
         "The audit was done from 2026-09-07 to 2026-09-11",
         "The rollout moved from 2026-10-05 to 2026-11-02, everyone is on it"]
def stale():
    b = Box(); b.day = "2026-12-21"; p = b.put(b.c / "rules/dates.md", MARK + "# D\n" + "".join(f"- {x} (2026-09, told by user)\n" for x in OVER + HOLDS)); before = p.read_bytes(); named = b.run("stale").split("\n\n")[0]
    ok("stale: a note that says until when it holds is named once that day is over", all(f"- {x} (" in named for x in OVER), [x for x in OVER if f"- {x} (" not in named])
    ok("stale: other days are left alone", not any(f"- {x} (" in named for x in HOLDS), [x for x in HOLDS if f"- {x} (" in named]); ok("stale: nothing is changed", p.read_bytes() == before)
    b = Box(); b.day = "2026-12-21"; rnd = random.Random(5)
    for i in range(20): b.put(b.c / f"rules/t{i}.md", MARK + f"# T{i}\n" + "".join(f"- The {' '.join(rnd.sample(WORDS, 5))} goes to queue {i * 20 + j} (2026-{rnd.randrange(1, 12):02d}, told by user)\n" for j in range(20)))
    t = time.time(); out = b.run("stale"); t = time.time() - t; ok("stale: 400 notes in 20 files are looked through within 20 seconds, and 30 older ones at most are shown", t < 20 and 1 <= ("\n" + out).count("\n[") <= 30, f"{t:.1f} s"); print(f"stale on 400 notes: {t:.1f} s")
    b = Box(); b.start(); planted.repo({"notes": [], "repos": {"p": {"files": {"a.py": "x = 1\n"}, "deleted": {"b.py": "ledger = newCheckout(1)\n"}}}}, "p", b.proj)
    b.put(b.proj / "CLAUDE.local.md", "- The report keeps a `ledger` of its own (2026-11, told by user)\n- Orders go through `newCheckout` (2026-11, told by user)\n"); out = b.run("stale")
    ok("stale: a name of the code that is gone is named, an ordinary word in backticks is not (on a Mac with LANG set)", "newCheckout is no longer in" in out and "ledger is no longer" not in out, out)
    b = Box(); b.start(); out = b.run("stale"); ok("stale: with no notes it says so", out.startswith("No note has run out"), out)
    # ask mode: the list is the reply that names the lines, and the answer to it is enough to remove one of them
    told = ["Billing exports go to Marta on Fridays", "The staging gateway listens on port 7443"]; row = lambda who, text: json.dumps({"type": who, "sessionId": "s1", "message": {"role": who, "content": text if who == "user" else [{"type": "text", "text": text}]}}, separators=(",", ":"))
    def after(answer, words):
        b = Box(); b.start(); b.put(b.c / "self-improve/settings.md", "mode: ask\n"); b.put(b.c / "rules/team.md", MARK + "# T\n" + "".join(f"- {x} (2026-03, told by user)\n" for x in told))
        b.put(b.c / "projects/-p/s1.jsonl", "\n".join([row("user", "check my notes"), row("assistant", "These should go:\n" + "\n".join(f"{i}. {x} (a newer note says otherwise)" for i, x in enumerate(told, 1)) + "\nWhich numbers should I remove?"), row("user", answer)]) + "\n")
        out = b.call("note", "team", "--remove", told[0], "--ok", *(["--answer", words] if words else []), "--session", "s1"); return told[0] not in b.read("rules/team.md"), out
    for answer in ("1", "1 and 2", "remove the first one", "yes, both"): gone, out = after(answer, answer); ok(f"ask mode: a line of the list goes after the answer \"{answer}\"", gone, out)
    gone, out = after("1", None); ok("ask mode: a line the user told does not go without their words", not gone and out.startswith("Not changed"), out)
    skill = (PLUGIN / "skills/notes-cleanup/SKILL.md").read_text(encoding="utf-8")
    ok("notes-cleanup skill: starts from the script's list, and nothing goes without a yes, in auto mode too", 'hooks/si.sh" stale` from the repo' in skill and "**Nothing is removed without the user's yes, in auto mode too.**" in skill and "remove the line." not in skill and "keep the line, however old" in skill)
def sets(name):
    s, g, notes, out = planted.score(PLUGIN.parent / f"dev/planted/{name}.json"); plain = sum(n["label"] == "stale" and n["kind"] != "contradicted" for n in notes)
    return name, len(s), sum(n["paired"] for n in notes), len(g), plain, out

if __name__ == "__main__":
    with ThreadPoolExecutor(4) as ex:
        rest = ex.submit(stale); scored = ex.map(sets, ["tune", "held-a", "held-c"]); rest.result()
    for name, s, pairs, g, plain, out in scored:
        ok(f"planted notes, {name}: at least 18 of 20 are named or stand beside the note that contradicts them", s + pairs >= 18, out[-900:])
        ok(f"planted notes, {name}: what ran out, is gone or is unused is named, and at most 1 of 40 good ones", s >= plain and g <= 1, f"{s} of {plain}, {g} good")
        print(f"planted notes, {name}: {s} named, {pairs} beside the newer note, {g} good ones named")
    report()
