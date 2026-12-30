"""Rule A: both lines name a field (snake_case word, or a word right before : or =), and none in common. Rule B: few words in common (below .6 of the shorter)."""
import json,re
def keys(s):
    s=re.sub(r'https?://\S+','',s); return {k.lower() for k in re.findall(r'\b[A-Za-z][a-z0-9]*(?:_[A-Za-z0-9]+)+\b',s)}|{k.lower() for k in re.findall(r'[`" ]([A-Za-z][\w-]*)`?"?\s?[:=]\s?["`]?[\w-]',s) if not k.lower() in ('repos','step','note')}
w=lambda s:set(re.findall(r'[a-z0-9]+',s.lower()))
A=lambda a,b: bool(keys(a)) and bool(keys(b)) and not keys(a)&keys(b)
B=lambda a,b: len(w(a)&w(b))/min(len(w(a)),len(w(b)))<.6
if __name__=='__main__':
    P=json.load(open('pairs.json')); H=[r for r in P if A(r[5],r[6])]; print('sessions:',len(P),'replacements, rule A hits',len(H),'rule B hits',sum(B(r[5],r[6]) for r in P)); [print('  ',r[1],r[4],r[5][:110],'=>',r[6][:110]) for r in H]
    # made-up pairs. OK = a real correction; BAD = the wrong line was picked
    OK=[l.split(' => ') for l in '''Every header needs insurer_ref: HLQ-7715 => Every header needs policy_ref: HLQ-7715, the field was renamed
Read the token from GATEWAY_TOKEN => Read the token from PORTKEY_API_KEY
Nightly loads run in dag load_orders => Nightly loads run in dag ingest_orders
Revenue comes from the column net_amount => Revenue comes from the column amount_eur
Start the tests with make test_fast => Start the tests with make check_unit
Orders live in the table raw.orders_v2 => Orders live in the table core.fact_orders
The feature flag for checkout is new_checkout => The feature flag for checkout is checkout_v3
Set timeout_s = 30 for the export => The export needs no timeout_s any more, set max_wait = 90
The region is eu_west => The region is us_east
Alerts are named <team>_<symptom> => Alerts are named svc-<team>-<symptom>
Deploys happen on Tuesday => Deploys happen on Thursday
Ask Ana before a rollback => Ask Priya before a rollback
Use tabs in Go files => Use four spaces in Go files
The staging host is build03 => The staging host is build07
Start every reply with Upshot: => Start every reply with Digest:
Never squash merges => Squash merges are fine since May
Call the API with http_client => Go through the gateway, never call a provider directly
Branches are called feature/<ticket> => Branch names start with the ticket number
Reports go out at 8:00 => Finance gets the report by noon
Log in with user=svc_loader => Log in with role=etl_writer
The retry count is max_retries=3 => The retry count is attempts=5
Use snake_case keys such as user_id => Keys are camelCase, such as userId
Run dbt with --target dev_eu => Run dbt with --target prod_ro
The metric is called dau_strict => The metric is called active_users_7d
Mark borrowed lamps with on_loan: true => Mark borrowed lamps with status: borrowed'''.split('\n')]
    BAD=[l.split(' => ') for l in '''Every header needs insurer_ref: HLQ-7715 => Every header needs filed_under: slate-83
Every card gets shift_mark = kestrel-47 => Every card gets shelf_row = 12
Every sheet carries watch_tag: skua => Every sheet carries crew_mark: teal
Set timeout_s = 30 for the export => Set batch_size = 500 for the export
Orders live in the table raw.orders_v2 => Customers live in the table raw.customers_v2
Read the token from GATEWAY_TOKEN => Read the region from GATEWAY_REGION
Deploys happen on Tuesday => Reviews happen on Thursday
Ask Ana before a rollback => Ask Priya before a schema change
Use tabs in Go files => Use double quotes in Python files
The staging host is build03 => The production host is web12
Start every reply with Upshot: => End every commit with the ticket number
Reports go out at 8:00 => Backups run at 2:00
The spare key lives in the green box => The spare lamps live in the red box
Never squash merges => Never rebase main
The retry count is max_retries=3 => The pool size is workers=8'''.split('\n')]
    for n,S in (('real corrections, wrongly held up',OK),('wrong line, caught',BAD)): print(n,'A',sum(A(*x) for x in S),'B',sum(B(*x) for x in S),'either',sum(A(*x) or B(*x) for x in S),'of',len(S))
