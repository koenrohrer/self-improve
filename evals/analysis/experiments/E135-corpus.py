import json, sys, os, re
SIM="/tmp/sim"
rounds=sorted([r for r in os.listdir(SIM) if re.fullmatch(r"r\d+[a-z]?",r) and os.path.exists(f"{SIM}/{r}/ledger.jsonl")], key=lambda r:(int(re.match(r"r(\d+)",r).group(1)),r))
info={}
for r in rounds:
    P=[]; S=set()
    for l in open(f"{SIM}/{r}/ledger.jsonl"):
        try: e=json.loads(l)
        except Exception: continue
        if e.get("event")=="prompt": P.append(e["text"]); S.add(e["sid"])
    snaps=len(os.listdir(f"{SIM}/{r}/snaps")) if os.path.isdir(f"{SIM}/{r}/snaps") else 0
    info[r]=(P,len(S),snaps)
big=[r for r in rounds if len(info[r][0])>=50]
print("rounds with 50 or more prompts:",[(r,len(info[r][0]),info[r][1],info[r][2]) for r in big])
for i,a in enumerate(big):
    for b in big[i+1:]:
        A,B=set(info[a][0]),set(info[b][0]); j=len(A&B)/len(A|B)
        if j>0.3: print(f"  same script: {a} {b} overlap {j:.2f}")
