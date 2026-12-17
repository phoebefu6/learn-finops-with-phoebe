"""Runs every design in bill_model.py and in assets/bill-live.js and compares all results."""
import itertools, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bill_model as B
A = os.path.join(B.R, "assets"); SETS = dict(cut=B.CUTS, split=B.SPLIT, unit=B.UNIT, commit=B.COMMIT)
D = {k: [dict(zip(v, x)) for x in itertools.product(*v.values())] for k, v in SETS.items()}
def js(edit=""):
    code = f"const fs=require('fs');let s=fs.readFileSync('{A}/bill-live.js','utf8');{edit}(0,eval)(fs.readFileSync('{A}/bill-data.js','utf8')+'globalThis.PELLOW_BILL=PELLOW_BILL;');(0,eval)(s);const D={json.dumps(D)};console.log(JSON.stringify(Object.fromEntries(Object.keys(D).map(k=>[k,D[k].map(FIN[k])]))))"
    return json.loads(subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True).stdout)
def near(a, b):
    if isinstance(a, dict): return a.keys() == b.keys() and all(near(a[k], b[k]) for k in a)
    if isinstance(a, list): return len(a) == len(b) and all(map(near, a, b))
    return a == b if a is None or isinstance(a, (bool, str)) or b is None else abs(a - b) < .011 if abs(a) > 1 else abs(a - b) < 2e-6
P = {k: [getattr(B, k)(d) for d in v] for k, v in D.items()}
J, X = js(), js("s=s.replace('large: [4, 20]','large: [4, 21]').replace('u += 4;','u += 3;').replace('Operations: 45','Operations: 44');")
for k in D: print(k, len(D[k]), "designs,", sum(not near(a, b) for a, b in zip(P[k], J[k])), "differ; planted change found in", sum(not near(a, b) for a, b in zip(P[k], X[k])))
ok = [(r["bill"], r["effort"], d) for r, d in zip(P["cut"], D["cut"]) if all(r["kept"].values())]
print("all six promises:", len(ok), "lowest:", min(ok, key=lambda x: x[0]))
