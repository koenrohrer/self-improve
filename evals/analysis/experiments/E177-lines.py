"""Experiment 177: the note lines of each corpus round and the sessions of their life. No matching."""
import json, os, re, sys
RE_PROV = re.compile(r"\s*\((\d{4}-\d{2})[^)]*\)\s*$")
def notes_of(snap):
    out = {}
    for k, v in snap.items():
        if not isinstance(v, str): continue
        base = k.split("/")[-1]
        if base in ("self-improve-index.md", "self-improve-state.md", "log.md") or not base.endswith(".md"): continue
        if not (base == "CLAUDE.local.md" or "<!-- managed by self-improve" in v): continue
        for line in v.split("\n"):
            if line.startswith("- "):
                out[(k, RE_PROV.sub("", line[2:]).strip())] = line
    return out
def round_lines(r):
    w = f"/tmp/sim/{r}"; led = [json.loads(l) for l in open(f"{w}/ledger.jsonl")]
    sess = []; seen = set()
    for e in led:
        if e.get("event") == "start" and e["sid"] not in seen: seen.add(e["sid"]); sess.append((e["sid"], e["repo"]))
    turns = {}
    for e in led:
        if e.get("event") == "prompt": turns.setdefault(e["sid"], []).append((e["turn"], e["text"]))
    life = {}
    for i, (sid, repo) in enumerate(sess):
        snaps = sorted([f for f in os.listdir(f"{w}/snaps") if f.startswith(sid + "-")], key=lambda f: int(f.split("-")[-1].split(".")[0]))
        if not snaps: continue
        last = json.load(open(f"{w}/snaps/{snaps[-1]}"))
        for key, raw in notes_of(last).items():
            d = life.setdefault(key, {"file": key[0], "line": key[1], "raw": raw, "saved_in": sid, "saved_idx": i, "sessions": []})
            d["sessions"].append(i)
    rows = []
    for key, d in life.items():
        later = [j for j in d["sessions"] if j > d["saved_idx"]]
        repo_scoped = d["file"].endswith("CLAUDE.local.md")
        if repo_scoped:
            rrepo = sess[d["saved_idx"]][1]; later = [j for j in later if sess[j][1] == rrepo]
        d["later"] = [sess[j][0] for j in later]; rows.append(d)
    return sess, turns, rows
if __name__ == "__main__":
    tot = 0
    for r in sys.argv[1:]:
        sess, turns, rows = round_lines(r)
        n = sum(1 for d in rows if d["later"]); tot += n
        print(r, len(sess), "sessions;", len(rows), "lines;", n, "with later sessions;", sum(len(d["later"]) for d in rows), "pairs")
    print("total lines with later sessions", tot)
