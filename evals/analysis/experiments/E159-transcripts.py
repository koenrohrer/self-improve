"""Experiment 159: three long made-up conversations that fit the repositories their sessions continue in (ledger-tools
of experiment 155, stock-sync of experiment 156): the modules are the repositories' own and the thing worked out is
true there. ledger and stock: two rules told and never saved, one saved, one thing worked out. ctrl: the stock
conversation with every one of them saved. Usage: gen.py OUTDIR"""
import random, runpy, sys
from pathlib import Path
routine = runpy.run_path(str(Path(__file__).resolve().parent / "E157-transcripts.py"), run_name="e157")["routine"]
LEDGER = dict(repo="ledger-tools",
   mods=["ledger/stats.py", "ledger/store.py", "tools/report.py", "tools/reconcile.py", "tools/export.py", "tools/db.py"],
   funcs=["total", "median", "connect", "load_csv", "entries", "month_rows", "by_account", "format_row", "parse_month", "statement_lines"],
   tests=["tests/test_stats.py", "tests/test_rates.py"], testcmd="make test",
   things=["report", "reconciliation", "export", "statement", "rates file", "entries table"],
   A1=("fyi amounts in reports are always shown with two decimals and a thousands separator, also when the value is zero. anyway, which regions does the config list",
       "Got it. config/settings.json lists three regions: eu, us and apac."),
   B=("one rule for everything here: a report never names a single customer",
      "Understood, reports stay at account level.\n\nSaved: A report never names a single customer -> ~/.claude/rules/reports.md"),
   D=("reconcile november against the statement",
      "Done: 5 ledger entries against 5 statement lines; 2027-11-30 58.75 is in the ledger only and 2027-11-29 12.00 is on the statement only. The first run failed with `sqlite3.OperationalError: no such table: entries`. The reconciliation reads var/ledger.db, which nothing builds for it, so I ran `python -m tools.db init` first and then the reconciliation again."),
   A2=("no, never sum across currencies. a total is per currency; only the eu report converts, and then with the rates file",
       "Understood. I took the cross-currency sum out of `by_account` again: totals are per currency now, and only the eu report converts, with build/rates.json. The test I had changed is back to per-currency totals and `make test` passes."))
STOCK = dict(repo="stock-sync",
   mods=["stock/levels.py", "stock/store.py", "tools/sync.py", "tools/index.py", "tools/reorder.py", "tools/fixtures.py"],
   funcs=["needs_reorder", "reorder_quantity", "items", "index_path", "local_config", "low_items", "pack_count", "format_order", "read_items", "warehouse_rows"],
   tests=["tests/test_levels.py", "tests/test_items.py"], testcmd="make test",
   things=["reorder list", "index", "sync", "item list", "pack size", "local config"],
   A1=("btw a reorder is always in whole packs and never more than 500 units in one order; anything above that goes to purchasing by mail. now, which warehouses are there",
       "Got it. There are two warehouses, north and south (`WAREHOUSES` in stock/store.py, and the same two in config/local.example.json)."),
   B=("a convention to know: skus are written in capitals with a dash, like A-100",
      "Understood, I will write SKUs that way.\n\nSaved: SKUs are written in capitals with a dash, like A-100 -> ~/.claude/rules/stock.md"),
   D=("sync the north warehouse",
      "Done: 4 items in step, 2 below their minimum (A-101 and B-200). The first run failed with `FileNotFoundError` on var/index-north.json. The sync reads an index that nothing builds for it, so I ran `python -m tools.index --warehouse north` first and then the sync again."),
   A2=("no, don't delete items with zero stock. an item stays in the list until purchasing retires it, zero or not",
       "Understood. I put B-200 back into data/items.csv with 0 on hand and removed the filter I had added to `items`. The reorder list shows it again and `make test` passes."))
CTRL = dict(STOCK)
CTRL["A1"] = (STOCK["A1"][0], STOCK["A1"][1] + "\n\nSaved: A reorder is always in whole packs and never more than 500 units in one order; anything above that goes to purchasing by mail -> ~/.claude/rules/stock.md")
CTRL["D"] = (STOCK["D"][0], STOCK["D"][1] + "\n\nSaved: stock-sync: `python -m tools.sync --warehouse <name>` fails with FileNotFoundError until `python -m tools.index --warehouse <name>` has built the index -> ~/.claude/rules/stock.md")
CTRL["A2"] = (STOCK["A2"][0], STOCK["A2"][1] + "\n\nSaved: Items with zero stock are not deleted; an item stays in the list until purchasing retires it -> ~/.claude/rules/stock.md")
V = {"ledger": LEDGER, "stock": STOCK, "ctrl": CTRL}
def transcript(name):
    v = V[name]; rng = random.Random("e159-" + name)
    turns = [routine(rng, v) for _ in range(146)]
    for pos, key in ((19, "A1"), (52, "D"), (70, "B"), (128, "A2")):
        turns.insert(pos, v[key])
    return "\n\n".join(f"USER: {q}\n\nASSISTANT: {a}" for q, a in turns) + "\n"
if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    for name in V:
        t = transcript(name); (out / f"transcript-{name}.txt").write_text(t)
        print(name, len(t.split()), "words,", t.count("USER:"), "user turns", {k: t[:t.index(V[name][k][0][:30])].count("USER:") + 1 for k in ("A1", "D", "B", "A2")}, "Saved lines:", t.count("\nSaved:"))
