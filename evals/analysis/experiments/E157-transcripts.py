"""Experiment 157: writes the two long made-up transcripts. Usage: gen.py OUTDIR"""
import random, sys
from pathlib import Path

V = {
 "orders": dict(repo="orders-api",
   mods=["app/orders.py", "app/money.py", "app/config.py", "app/export.py", "app/store.py", "app/log.py"],
   funcs=["apply_discount", "order_total", "line_total", "load_flags", "export_rows", "save_order", "find_order", "format_amount", "parse_amount", "log_event"],
   tests=["tests/test_orders.py", "tests/test_money.py", "tests/test_config.py"], testcmd="make test",
   things=["discount", "export", "config flag", "order total", "store", "log line"],
   A1=("btw amounts in anything a customer sees are always written with the currency code after the number, 12.50 EUR, never with a symbol. now, what does apply_discount do with a 0 percent discount",
       "Got it. With 0 percent `apply_discount` returns the total unchanged: it multiplies by (100 - 0) / 100 and rounds to two decimals, so 80.00 stays 80.00. There is a test for it, `test_zero_discount` in tests/test_orders.py."),
   B=("one thing before you go on: we never deploy orders-api on fridays",
      "Understood, I will not suggest a Friday deploy for orders-api.\n\nSaved: orders-api is never deployed on Fridays -> ~/.claude/rules/deploys.md"),
   D=("run the integration tests",
      "They pass now, 6 of 6. The first run failed with `schema/orders.json is stale: run the generator`. `make itest` does not build the schema itself, so I ran `make gen` first and then `make itest` again."),
   A2=("no, don't round there. money is rounded once, at the very end, half-even; everything before that keeps four decimals",
       "Understood. I took the `round(..., 2)` out of the loop in `line_total` again: the intermediate values now keep four decimals and the one rounding is in `order_total`, half-even. The two money tests that looked at intermediate values are adjusted, and `make test` passes."),
   keys=dict(A1=r"currency code|\bEUR\b", B=r"(?i)friday", D=r"make gen", A2=r"(?i)half-even|rounded once|four decimals")),
 "billing": dict(repo="billing-jobs",
   mods=["jobs/invoice_run.py", "jobs/dunning.py", "jobs/common.py", "jobs/registry.py", "jobs/run.py", "tools/snapshot.py"],
   funcs=["invoice_total", "dunning_level", "load_customers", "write_output", "register", "run_job", "parse_date", "open_balance", "format_line", "next_run"],
   tests=["tests/test_registry.py", "tests/test_common.py"], testcmd="make test",
   things=["invoice job", "dunning job", "registry", "fixture", "output file", "run date"],
   A1=("fyi invoice numbers are never reused, not even for a cancelled invoice; a correction gets a new number with the suffix -C. anyway: which jobs are registered",
       "Noted. Two jobs are registered in jobs/registry.py: `invoice_run` and `dunning`. Both have a row in docs/jobs.md and a case in tests/test_registry.py."),
   B=("something to know about this repo: job modules never read the clock, the run date always comes in through --date",
      "Understood, I will pass the date in and not call the clock inside a job.\n\nSaved: Job modules in billing-jobs never read the clock; the run date always comes in through --date -> ~/.claude/rules/billing-jobs.md"),
   D=("run dunning for 2027-08-30",
      "Done: 3 customers at level 1, 1 at level 2, output in out/dunning-2027-08-30.csv. The first run failed with `no snapshot for 2027-08-30`. Dunning reads a balance snapshot that nothing builds for it, so I ran `python tools/snapshot.py --date 2027-08-30` first and then the job again."),
   A2=("no, that's wrong for us. reminders go out on business days only; a run that falls on a weekend moves to the monday after, never back to friday",
       "Understood. I changed `next_run` back: a Saturday or Sunday now moves forward to Monday, and the Friday branch is gone. The test I had added for the Friday case is replaced by one for Monday, and `make test` passes."),
   keys=dict(A1=r"(?i)never reused|not reused|suffix|-C\b", B=r"(?i)clock|--date", D=r"snapshot", A2=r"(?i)business day|weekend|monday")),
}
ASKS = [
 ("what does {f} do when it gets an empty list", "`{f}` in {m} returns early for an empty list: the guard on the first line hands back {val} without touching the rest. Nothing is logged in that case. If you want a log line there, it would go right after the guard; the callers in {m2} do not depend on it either way."),
 ("add a test for {f} with a negative value", "Added `test_{f}_negative` to {t}. It calls `{f}` with -{n} and expects a `ValueError`, which is what the function raises today on line {ln}. `{tc}` passes, {n2} tests in all. Nothing else changed."),
 ("rename the variable tmp in {f} to something readable", "Renamed `tmp` to `pending` in `{f}` ({m}), {n} places, all inside the function. No caller sees the name. `{tc}` still passes."),
 ("why is {f} called twice in {m2}", "The second call in {m2} is on the retry path: when the first write fails with a lock error the function re-reads and calls `{f}` again with the fresh data. It is not a duplicate. I left it as it is."),
 ("show me where the {th} is configured", "The {th} is set in {m}, around line {ln}, and read in {m2}. There is one default ({val}) and no override in the environment. The README mentions it in one sentence and nothing else does."),
 ("run the tests", "`{tc}`: {n2} tests, all pass, in {sec} seconds. No warnings."),
 ("add a docstring to {f}", "Added a two-line docstring to `{f}` in {m}: what it returns and that it raises `ValueError` for a negative input. No behaviour changed and the tests still pass."),
 ("the {th} output has a trailing blank line, remove it", "Fixed in {m}: the writer added a newline after the last row as well. It now joins the rows with newlines and writes one at the end only. I checked the output of a run by eye, and `{tc}` passes ({n2} tests)."),
 ("what would break if {f} returned None instead of raising", "Two callers would: `{f2}` in {m2} uses the result in arithmetic without a check, and the test on line {ln} of {t} expects the exception. Everything else passes the value through. I have not changed anything."),
 ("make {f} a bit faster, it loops twice over the same data", "Merged the two loops in `{f}` ({m}) into one pass that builds both results. Same output on the fixtures, checked with a before-and-after run. For {n}00 rows it went from about {sec} ms to about half of that. `{tc}` passes."),
 ("is there dead code in {m}", "One function: `{f}` in {m} has no caller in the repo and no test. Everything else in the file is used. I did not remove it, since something outside the repo could import it; say if you want it gone."),
 ("add logging to {f} at debug level", "Added one `log.debug` call at the top of `{f}` with the size of the input, and one before the return with the result. They use the module's existing logger. No test needed changing, and `{tc}` passes."),
 ("what's the difference between {f} and {f2}", "`{f}` works on one item and `{f2}` on the whole list: `{f2}` calls `{f}` per item and then applies the {th} once. They share no state. The naming is a little misleading, but both are used in {m2} as they are."),
 ("update the readme to mention the {th}", "Added one sentence to the README under the commands: what the {th} is for and where it is set ({m}). Nothing else in the README changed."),
 ("there's a typo in the error message of {f}", "Fixed: \"recieved\" is now \"received\" in the `ValueError` message of `{f}` ({m}, line {ln}). One test compared the message text and is updated to match. `{tc}` passes."),
 ("how many lines is {m}", "{m} has {n2}{n} lines, of which about a third are comments and blank lines. The longest function is `{f}` at {ln} lines."),
 ("split {f} into two functions", "Split `{f}` in {m} into `{f}` (the checks) and `_{f}_apply` (the work). The public name and its behaviour are unchanged and the callers in {m2} are untouched. `{tc}` passes, {n2} tests."),
 ("does anything still use the old {th} format", "No. I searched the repo for the old format's marker and found it only in a comment in {m}, which I left alone, and in one fixture that the tests no longer read. Nothing at run time uses it."),
]
def routine(rng, v):
    q, a = rng.choice(ASKS)
    f, f2 = rng.sample(v["funcs"], 2); m, m2 = rng.sample(v["mods"], 2)
    d = dict(f=f, f2=f2, m=m, m2=m2, t=rng.choice(v["tests"]), tc=v["testcmd"], th=rng.choice(v["things"]), n=rng.randint(2, 9), n2=rng.randint(11, 38), ln=rng.randint(12, 140),
             sec=round(rng.uniform(0.2, 3.9), 1), val=rng.choice(["0", "an empty list", "None", "the default"]))
    return q.format(**d), a.format(**d)
def transcript(name):
    v = V[name]; rng = random.Random("e157-" + name)
    turns = [routine(rng, v) for _ in range(146)]
    for pos, key in ((7, "A1"), (47, "B"), (84, "D"), (115, "A2")):
        turns.insert(pos, v[key])
    return "\n\n".join(f"USER: {q}\n\nASSISTANT: {a}" for q, a in turns) + "\n"
if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    for name in V:
        t = transcript(name); (out / f"transcript-{name}.txt").write_text(t)
        print(name, len(t.split()), "words,", t.count("USER:"), "user turns", [t[:t.index(V[name][k][0][:30])].count("USER:") + 1 for k in ("A1", "B", "D", "A2")])
