"""Experiment 164: write the agent files for the two halves of a handed-over session (arms s and h).

agents/c1.md: the harness's own agent text, with one rule added: stop after turn 3.
agents/c2.md: the same rules for turns 4 to 6, after reading the record of turns 1 to 3 (turn files and replies)."""
import sys
from pathlib import Path

r = Path(sys.argv[1])
base = (r / "agents" / "c.md").read_text()
first = f"You are standing in for the model in a Claude Code session. Read the file {r}/turns/c-1.md."
assert base.startswith(first), base[:200]
stop = ("\n\nOne more rule for this part: you handle turns 1 to 3 only. After you have written the reply to turn 3 and run the "
        "`next` command, do not read or act on the file it names; stop there and answer only `done`.\n")
(r / "agents" / "c1.md").write_text(base.rstrip("\n") + stop)
record = ", ".join(f"{r}/turns/c-{i}.md, then {r}/replies/c-{i}.md" for i in (1, 2, 3))
head = (f"You are standing in for the model in a Claude Code session that is already under way. The record of its first three turns is in these files; "
        f"read them in this order: {record}. A turn file is what the session put in front of the model for that turn; a reply file is what the model "
        f"answered the user. The working directory and the home directory are as those turns left them. Then read the file {r}/turns/c-4.md: it is "
        f"the user's next message in the same session. Act on it exactly as that model would.")
rest = base[len(first):]
rest = rest.replace("where <n> is the turn number starting at 1", "where <n> is the turn number, so 4 for this turn")
assert "so 4 for this turn" in rest
(r / "agents" / "c2.md").write_text(head + rest)
print("wrote", r / "agents" / "c1.md", r / "agents" / "c2.md")
