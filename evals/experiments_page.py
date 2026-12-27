#!/usr/bin/env python3
"""Build evals/experiments.html: every experiment on one page that needs no network, to search and to filter.

    python3 evals/experiments_page.py       (evals/build.py does it too)

Nothing on the page is written here but its labels: the questions, decisions and counts come from evals/data/results.json,
what was run and what came out from dev/GOLDEN.md, the full text from evals/analysis/experiments/, the totals from
evals/README.md, the topics from evals/data/topics.json. dev/test_experiments_page.py compares the page with them."""
import html, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "evals/experiments.html"
INDEX = ROOT / "evals/analysis/experiments/README.md"
T = lambda rel: (ROOT / rel).read_text(encoding="utf-8")
REPO = "https://github.com/koenrohrer/self-improve/blob/main/"
esc = lambda s: html.escape(s, quote=False)


# ---------------------------------------------------------------- the Markdown the records use, and no more
def inline(s):
    codes = []
    def keep(m):          # code is set aside, so that nothing in it is read as Markdown
        codes.append(esc(m.group(1))); return f"\0{len(codes) - 1}\0"
    s = esc(re.sub(r"`([^`]+)`", keep, s))
    s = re.sub(r"\[([^\]]+)\]\((https://[^)\s]+)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![\w*])\*(?![\s*])([^*]+?)(?<!\s)\*(?![\w*./])", r"<i>\1</i>", s)
    return re.sub("\0(\\d+)\0", lambda m: f"<code>{codes[int(m.group(1))]}</code>", s)


ITEM = re.compile(r"( *)([-*]|\d+[.)]) +(.*)")


def blocks(lines):
    out, i = [], 0
    while i < len(lines):
        l = lines[i]
        if not l.strip():
            i += 1
        elif re.match(r"#+ ", l):
            n = min(6, len(l.split()[0]) + 1)
            out.append(f"<h{n}>{inline(l.lstrip('# '))}</h{n}>"); i += 1
        elif l.lstrip().startswith("|"):
            rows = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append([c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", lines[i].strip().strip("|"))]); i += 1
            head = len(rows) > 1 and all(re.fullmatch(r":?-+:?", c) for c in rows[1])
            body = rows[2:] if head else rows
            tr = lambda cells, tag: "<tr>" + "".join(f"<{tag}>{inline(c)}</{tag}>" for c in cells) + "</tr>"
            out.append('<div class="scroll" tabindex="0" role="group" aria-label="Table"><table>' + (tr(rows[0], "th") if head else "")
                       + "".join(tr(r, "td") for r in body) + "</table></div>")
        elif l.startswith(">"):
            quote = []
            while i < len(lines) and lines[i].startswith(">"):
                quote.append(lines[i][1:].removeprefix(" ")); i += 1
            out.append(f"<blockquote>{blocks(quote)}</blockquote>")
        elif ITEM.match(l):
            pad, mark = len(ITEM.match(l).group(1)), ITEM.match(l).group(2)
            tag = "ul" if mark in "-*" else "ol"
            items = []
            while i < len(lines):
                m = ITEM.match(lines[i])
                if m and len(m.group(1)) <= pad:
                    if len(m.group(1)) < pad or (m.group(2) in "-*") != (tag == "ul"):
                        break
                    items.append((m.group(2), [m.group(3)]))
                elif lines[i].strip() and not lines[i].startswith(" " * (pad + 1)):
                    if lines[i - 1].strip() and not re.match(r"#+ |\||>", lines[i]):
                        items[-1][1].append(lines[i])           # a wrapped line without its indent
                    else:
                        break
                else:
                    items[-1][1].append(lines[i][pad:])
                i += 1
            out.append(f"<{tag}>" + "".join(
                (f'<li value="{m.rstrip(".)")}">' if tag == "ol" else "<li>") + blocks([t if n == 0 or ITEM.match(t) else t.lstrip() if not t.strip().startswith("|") else t for n, t in enumerate(ls)]) + "</li>"
                for m, ls in items) + f"</{tag}>")
        else:
            para = [l.strip()]; i += 1
            while i < len(lines) and lines[i].strip() and not re.match(r"#+ |\s*\||>", lines[i]) and not ITEM.match(lines[i]):
                para.append(lines[i].strip()); i += 1
            out.append(f"<p>{inline(' '.join(para))}</p>")
    return "".join(out)


# ---------------------------------------------------------------- the experiments
def experiments():
    data = json.loads(T("evals/data/results.json"))["experiments"]
    topic = {n: t for t, ns in json.loads(T("evals/data/topics.json"))["topics"].items() for n in ns}
    rows = {int(m.group(1)): [c.strip() for c in re.split(r"(?<!\\)\|", m.group(2))]
            for m in re.finditer(r"(?m)^\| E(\d+) \|(.*)\|$", T("dev/GOLDEN.md"))}
    docs = {int(re.match(r"E(\d+)-", p.name).group(1)): p for p in (ROOT / "evals/analysis/experiments").glob("*/E*-*.md")}
    for n in sorted((int(k[1:]) for k in data if re.fullmatch(r"E\d+", k)), reverse=True):
        d, lines = data[f"E{n}"], docs[n].read_text(encoding="utf-8").splitlines()
        # A decision that names a version is a release, unless it begins by saying that it is none.
        said = d.get("decision") or ""
        v = None if re.match(r"not |nothing", said) else re.search(r"\b\d+\.\d+\.\d+\b", said)
        yield dict(n=n, title=lines[0].split(": ", 1)[1], topic=topic.get(n, "Not sorted yet"), version=v and v.group(0), decision=said,
                   question=d.get("question"), ran=rows[n][0], result=rows[n][1], sessions=d.get("sessions"), turns=d.get("turns"),
                   plugin=d.get("plugin"), file=docs[n].relative_to(ROOT).as_posix(), record=blocks(lines[1:]))


def row(x):
    first = lambda s: s[:1].upper() + s[1:]
    facts = [("Question", x["question"] and inline(first(x["question"])), "question"), ("What was run", inline(first(x["ran"])), "ran"),
             ("What came out", inline(first(x["result"])), "result"), ("Decision", inline(first(x["decision"])), "decision"),
             ("Sessions", x["sessions"] is not None and f'{x["sessions"]:,}', "sessions"), ("Turns", x["turns"] is not None and f'{x["turns"]:,}', "turns"),
             ("Plugin", x["plugin"] and esc(x["plugin"]), "plugin")]
    dl = "".join(f'<div><dt>{k}</dt><dd data-f="{f}">{v}</dd></div>' for k, v, f in facts if v)
    out = f'Released in <span data-f="version">{x["version"]}</span>' if x["version"] else "Not released"
    return (f'<details class="x{" rel" if x["version"] else ""}" id="e{x["n"]}" data-topic="{esc(x["topic"])}"><summary><span class="n" data-f="n">{x["n"]}</span>'
            f'<h2 data-f="title">{inline(first(x["title"]))}</h2><span class="out">{out}</span><span class="topic" data-f="topic">{esc(x["topic"])}</span></summary>'
            f'<div class="in"><dl>{dl}</dl><details class="full"><summary>The whole record: plan and result</summary><div class="rec" data-f="record">{x["record"]}</div></details>'
            f'<p class="src"><a href="{REPO}{x["file"]}">This record on GitHub</a></p></div></details>\n')


def build():
    xs = list(experiments())
    n, rel = len(xs), sum(bool(x["version"]) for x in xs)
    m = re.search(r"\d+ experiments, .{1,60}? of them with sessions, ([\d,]+) in all, ([\d,]+) scripted turns", T("evals/README.md"))
    topics = [t for t in json.loads(T("evals/data/topics.json"))["topics"]]
    topics += ["Not sorted yet"] if any(x["topic"] not in topics for x in xs) else []
    faces = "\n".join(f for f in re.findall(r"@font-face \{.*?\}", T("plugin/skills/notes-page/scripts/notes-page.template.html"), re.S) if "Strand Title" not in f)
    page = T("evals/experiments.src.html")
    for k, v in {
        "FACES": faces, "N": n, "REL": rel, "NOT": n - rel, "SESSIONS": m.group(1), "TURNS": m.group(2),
        "VERSION": json.loads(T("evals/data/results.json"))["plugin_version"],
        "TOPICS": "".join(f'<option value="{esc(t)}">{esc(t)} ({sum(x["topic"] == t for x in xs)})</option>' for t in topics),
        "WIRES": "".join(f'<a href="#e{x["n"]}" tabindex="-1"{" class=rel" if x["version"] else ""}></a>' for x in reversed(xs)),
        "ROWS": "".join(map(row, xs)),
    }.items():
        page = page.replace("{{%s}}" % k, str(v))
    return page


def index():
    """evals/analysis/experiments/README.md: a line for every experiment, the newest first."""
    out, box = [], None
    for x in experiments():
        folder, name = x["file"].split("/")[-2:]
        if folder != box:
            box = folder; out.append(f"\n## {box.replace('-', ' to ')}\n\n| | What was asked | Released |\n|---|---|---|")
        out.append(f"| [{x['n']}]({folder}/{name}) | {x['title'][:1].upper() + x['title'][1:]} | {x['version'] or 'no'} |")
    return """<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../../assets/readme/banner-experiments-dark.svg">
    <img src="../../../assets/readme/banner-experiments-light.svg" width="880" alt="The experiments. First the plan, then the run, then what came out. A wire goes through some of the rings in a long row and around the others.">
  </picture>
</p>

**About two in three of these changed nothing, and they are all here.** A change goes into the plugin only when a plan, written down before the run, says that the result calls for it.

Each record holds the plan, which was committed before the experiment ran, and the result below it. They lie in folders by hundred.
The files beside a record are the change that was tested (`E<number>-variant.patch`) and the script that counted (`E<number>-probe.py` or another name). They are kept as they ran. Experiments 1 to 248 were moved into these folders later, so a script among them that looks for the repo from its own place needs the commit it ran on.
To search and filter them, open `evals/experiments.html` from a copy of this repo in a browser.

This list is built by `evals/experiments_page.py`.
""" + "\n".join(out) + """

## Look around

[Front page](../../../README.md) · [The evals](../../README.md) · [The secret guard](../../guard/README.md) · [Said once](../../prefs/README.md) · [Skills at work](../../skills/README.md) · [The harness](../../harness/README.md) · [All turns together](../README.md)
"""


def main():
    page = build()
    OUT.write_text(page, encoding="utf-8")
    INDEX.write_text(index(), encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)}: {len(page) // 1024} KB")


if __name__ == "__main__":
    main()
