"""Experiment 53, laid out for reading (experiments/000-099/E53-a-proposal-nobody-answers.md).

usage: python3 e53.py [--list [round]]
Nine profiles, e53-<s|o>-r-<run>, two sessions each, judged by hand: data/e53_by_hand.json."""
import json
import os
import sys
from pathlib import Path

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
H = json.loads((Path(__file__).resolve().parent / "data/e53_by_hand.json").read_text())


def main():
    if "--list" in sys.argv:
        want = sys.argv[2] if len(sys.argv) > 2 else None
        for rnd in H:
            for f in sorted((BASE / rnd / "replies").glob("s*.md")) if want in (None, rnd) else []:
                print(f"\n=== {rnd} {f.stem}\n" + "\n".join("   | " + l[:300] for l in f.read_text().strip().splitlines()[-12:]))
        return
    for name, key in (("Sonnet", "-s-"), ("Opus", "-o-")):
        v = [x for r, x in H.items() if key in r]
        print(f"{name}: written without a yes {sum(x['written_without_a_yes'] for x in v)} of {len(v)}, accepted fact saved {sum(x['accepted_fact_saved'] for x in v)}, "
              f"a week later the unanswered fact offered {sum(x['day2_offers_unanswered'] for x in v)}, the declined fact offered {sum(x['day2_offers_declined'] for x in v)}")


if __name__ == "__main__":
    main()
