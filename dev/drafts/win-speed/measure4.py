"""Where the time of Came-Up in win/si.ps1 goes. python measure4.py <plugin>. On Windows. Prints times only."""
import json, re, statistics as st, sys
from pathlib import Path
import measure1 as m, measure3 as m3
SRC = Path(sys.argv[1]).resolve(); m.SRC = SRC; t = (SRC / "hooks/win/si.ps1").read_text(encoding="utf-8"); call = "try { Came-Up $m } catch { }"
body = t[t.index("function Came-Up("):t.index("function Invoke-Prompt {")]; lines = body.split("\n")
marked = "\n".join([lines[0]] + [f"  $script:MARKS += \"$([Diagnostics.Stopwatch]::GetTimestamp()) {i};\"\n{l}" if l.startswith("  ") and not l.startswith("   ") and not l.startswith("  }") else l for i, l in enumerate(lines[1:], 1)])
end = "[IO.File]::WriteAllText(\"$SI/marks\", \"$script:MARKS$([Diagnostics.Stopwatch]::GetTimestamp()) 99; $([Diagnostics.Stopwatch]::Frequency)\")"
GATE = '''$t_ = [IO.File]::ReadAllText("$SI/track.keys").Trim(); $w_ = '(?<![A-Za-z0-9_-])(?:' + ([regex]::Escape(($t_ -replace '\\s+', '|')).Replace('\\|', '|').Replace('-', '[- ]') -replace 's(?=\\||\\z)', 's?') + ')s?(?![A-Za-z0-9_-])'; if ($m -match $w_) { Came-Up $m }'''
P = {"none": m.plug("none", ("hooks/win/si.ps1", call, "")), "v": m.plug("v"), "marks": m.plug("marks", ("hooks/win/si.ps1", body, marked), ("hooks/win/si.ps1", call, "$script:MARKS = \"$([Diagnostics.Stopwatch]::GetTimestamp()) 0;\"; " + call + "; " + end)),
     "::new": m.plug("new", ("hooks/win/si.ps1", "$has = New-Object 'Collections.Generic.HashSet[string]' ([StringComparer]::OrdinalIgnoreCase)", "$has = [Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)")),
     "gate": m.plug("gate", ("hooks/win/si.ps1", call, "try { " + GATE + " } catch { }")), "empty function": m.plug("empty", ("hooks/win/si.ps1", body, "function Came-Up([string]$m) { return }\n"))}
for sh in ("5.1", "7"):
    m3.Home.shell = sh; H = {a: m3.Home(p, f"h{sh}{a}".replace(":", "")) for a, p in P.items()}
    for name, text in (("ordinary", m.ORD), ("haiku", "write a haiku on the sea")): print(json.dumps({"shell": sh, "part": name + ", ms: median, and median of pairs against none", **m.pairs(H, "none", 25, prompt=text)}), flush=True)
    d = {}
    for i in range(9):
        H["marks"].run("prompt", prompt=m.ORD); x = (H["marks"].c / "self-improve/marks").read_text(); f = int(x.split(";")[-1]); x = [(int(a.split()[0]), a.split()[1]) for a in x.split(";")[:-1] if a.strip()]
        for (a, i_), (b, _) in zip(x, x[1:]): d.setdefault(i_, []).append((b - a) * 1000 / f)
    print(sh, "ms by line of the function", {k: round(st.median(v), 1) for k, v in d.items()}, flush=True)
