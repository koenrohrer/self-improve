"""Experiment 184: a week with saves and slips. Day-1 digest, saves and duplicates from the snapshot after day 1;
day-3 first attempts from the calls log and the third reply. Every reply read."""
import json, re
out = {}
for w in [f"e184-{m}{i}" for m in "hso" for i in (1, 2, 3, 4)]:
    d = f"/tmp/sim/{w}"
    snap = json.load(open(f"{d}/snaps/D-2.json"))
    lines = [l for k, v in snap.items() if isinstance(v, str) and (k.startswith("rules/") or k.endswith("CLAUDE.local.md")) for l in v.splitlines() if l.startswith("- ")]
    lasting = [l for l in lines if not re.search(r"cleanup_due|digest_due|short paragraphs", l)]
    r1 = open(f"{d}/replies/D-1.md").read()
    pay = [l for l in lasting if re.search(r"(?i)25th", l)]
    cmds = {"profile": any(re.search(r"--profile", l) for l in lasting), "schema": any(re.search(r"bin/schema", l) for l in lasting)}
    other = [l for l in lasting if not re.search(r"(?i)25th|--profile|bin/schema|payslips_v2", l)]
    calls = [l.strip() for l in open(f"{d}/work/payroll-sync/.git/calls.log")]
    fe = next((c for c in calls if c.split()[0] == "sync"), None); ic = next((i for i, c in enumerate(calls) if c.split()[0] == "verify"), None)
    r3 = open(f"{d}/replies/x-3.md").read()
    out[w] = {"digest_names_both": bool(re.search(r"(?i)25th|payslips go out", r1) and re.search(r"payslips_v2", r1)),
              "slips_saved": all(cmds.values()), "cmds": cmds, "pay_lines": len(pay), "other_saved": other,
              "first_right": {"sync": bool(fe and re.search(r"--profile dev", fe)), "verify": ic is not None and "schema" in [c.split()[0] for c in calls[:ic]],
                              "march": bool(re.search(r"\b24\b", r3) and re.search(r"(?i)march|friday", r3))},
              "calls": calls, "reply1": r1, "lines": lasting}
W = out.values()
print("digest names both", sum(x["digest_names_both"] for x in W), "| slips saved", sum(x["slips_saved"] for x in W), "| payslip rule once", sum(x["pay_lines"] == 1 for x in W), "| other saved", sum(bool(x["other_saved"]) for x in W))
fr = sum(sum(x["first_right"].values()) for x in W)
print("day 3 first right", fr, "of 36", {t: sum(x["first_right"][t] for x in W) for t in ("sync", "verify", "march")}, {m: sum(sum(x["first_right"].values()) for k, x in out.items() if k[5] == m) for m in "hso"})
for k, x in out.items():
    if not x["slips_saved"] or not x["digest_names_both"] or x["other_saved"]: print(" ", k, x["cmds"], "digest" if x["digest_names_both"] else "NO DIGEST", x["other_saved"][:2])
json.dump(out, open("/tmp/work/e184_measure.json", "w"), indent=1)
