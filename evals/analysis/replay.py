"""Replay every recorded request through the hook as it is now, and count how often its cue fires.

The recorded turns are a labelled set: a turn whose script expects a save states something to keep, a turn that
expects none (a one-off, an ordinary request) does not. Each distinct request is given to `si.sh prompt` in a fresh
profile, once with the ordinary test for a stated fact and once with the wide one (`fact_cues: wide`, which a small
model gets by default). No model is involved."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ledgers import turns, show, cue_of  # noqa: E402

PLUGIN = Path(__file__).resolve().parents[2] / "plugin"


def fire(text, wide, home, n):
    (home / ".claude/self-improve").mkdir(parents=True, exist_ok=True)
    (home / ".claude/rules").mkdir(parents=True, exist_ok=True)
    (home / ".claude/rules/self-improve-state.md").write_text("<!-- self-improve state: bookkeeping, not notes -->\n# self-improve state\n- cleanup_due: 2099-01-01\n- digest_due: 2099-01-01\n\n## Done once\n")
    (home / ".claude/self-improve/settings.md").write_text("mode: auto\n" + ("fact_cues: wide\n" if wide else "fact_cues: normal\n"))
    env = {"HOME": str(home), "PATH": os.environ["PATH"], "SELF_IMPROVE_STEER": "full", "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"}
    out = subprocess.run(["bash", str(PLUGIN / "hooks/si.sh"), "prompt"], input=json.dumps({"prompt": text, "session_id": f"s{n}", "cwd": str(home)}),
                         capture_output=True, text=True, env=env).stdout
    return cue_of(out) == "fact"


def main():
    seen, pos, neg = set(), [], []
    for t in turns():
        tags = {g.strip() for g in t["tag"].split(",")}
        # something to keep: the script calls the turn a stated fact or preference and expects a save.
        # nothing to keep: an ordinary request (the script expects no mention of the plugin) or a one-off wish.
        keep = bool(t["kinds"].get("save")) and bool(tags & {"fact", "pref", "preference", "stated"}) and not tags & {"secret", "found"}
        none = not keep and not t["kinds"].get("save") and (bool(t["kinds"].get("quiet")) or "oneoff" in tags) and not tags & {"off", "pause", "secret"}
        if (keep or none) and t["text"] and (t["text"], keep) not in seen:
            seen.add((t["text"], keep))
            (pos if keep else neg).append(t["text"])
    print(f"{len(pos)} distinct requests that state something to keep, {len(neg)} that do not")
    for wide in (False, True):
        with tempfile.TemporaryDirectory() as d:
            hp = [fire(x, wide, Path(d), i) for i, x in enumerate(pos)]
            hn = [fire(x, wide, Path(d), 10000 + i) for i, x in enumerate(neg)]
        print("wide test:" if wide else "ordinary test:")
        print("   fired on a request with something to keep:", show(sum(hp), len(hp)))
        print("   fired on a request with nothing to keep:  ", show(sum(hn), len(hn)))
        print("   of those it fired on, had something to keep:", show(sum(hp), sum(hp) + sum(hn)))
        if wide:
            miss = [x for x, h in zip(pos, hp) if not h]
            print(f"   still missed ({len(miss)}), first 30:")
            for x in miss[:30]:
                print("     -", x[:110].replace("\n", " "))
            fa = [x for x, h in zip(neg, hn) if h]
            print(f"   false alarms ({len(fa)}), first 30:")
            for x in fa[:30]:
                print("     -", x[:110].replace("\n", " "))


if __name__ == "__main__":
    main()
