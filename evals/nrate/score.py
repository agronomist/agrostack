"""Profit lost ($/ha) against the best at-planting rate on each site's fitted response curve.
   python3 -I score.py OUTDIR [recommendations.jsonl ...]   (lines: {"arm","case","n_kg_ha"})"""
import sys, json, pathlib, statistics as st
LB, BU = 1.12085, 62.768          # kg/ha per lb/ac N; kg/ha per bu/ac corn
PC, PN, MAXN = 0.158, 0.88, 315.0

def yield_kg(case, n):
    c = case["curve_bu_ac_vs_lb_ac"]
    if c is None or not (c[1] or c[2]): return 0.0   # no response: only N cost matters
    a, b, k = c; x = n / LB
    if not k: x = min(x, case["plateau_lb_ac"])       # linear-plateau fit
    elif not case["quadratic_only"]: x = min(x, -b / (2 * k))
    return (a + b*x + k*x*x) * BU
def profit(case, n): return PC * yield_kg(case, n) - PN * n
def best(case): return max((i/10 for i in range(int(MAXN*10)+1)), key=lambda n: profit(case, n))
def loss(case, n): return profit(case, best(case)) - profit(case, n)
def summary(truth, recs, split):
    ids = [i for i, v in truth.items() if v["split"] == split and recs.get(i) is not None]
    L = [loss(truth[i], recs[i]) for i in ids]
    if not L: return (0, None, None, None)
    return (len(L), st.mean(L), st.median(L), st.mean(recs[i] - best(truth[i]) for i in ids))

def baselines(truth):
    dev = [v for v in truth.values() if v["split"] == "dev"]
    fixed = min(range(0, 316), key=lambda n: sum(loss(v, n) for v in dev))
    yg = lambda v, k: min(MAXN, max(0, k*v["expected_yield_kg_ha"] - v["legume_credit"]))
    k = min((i/10000 for i in range(0, 301)), key=lambda k: sum(loss(v, yg(v, k)) for v in dev))
    return {f"fixed {fixed} (fit on dev)": {i: fixed for i in truth},
            f"yield goal x {k:.4f} - legume (fit on dev)": {i: yg(v, k) for i, v in truth.items()},
            "farmer intended rate": {i: v["farmer_rate_kg_ha"] for i, v in truth.items()},
            "zero N": {i: 0 for i in truth}}

if __name__ == "__main__":
    truth = json.loads((pathlib.Path(sys.argv[1])/"truth.json").read_text())
    arms = baselines(truth)
    bad = 0
    for f in sys.argv[2:]:
        with open(f, encoding="utf-8") as fh:
            for line in fh:
                if not line.strip(): continue
                r = json.loads(line); n = r.get("n_kg_ha")
                if not isinstance(n, bool) and isinstance(n, (int, float)) and 0 <= n <= MAXN:
                    arms.setdefault(r["arm"], {}).setdefault(r["case"], []).append(n)
                else: bad += 1
    for a, d in arms.items():
        arms[a] = {i: (st.median(v) if isinstance(v, list) else v) for i, v in d.items()}
    for split in ("dev", "test"):
        print(f"\n{split.upper()} states\n| method | sites | mean loss $/ha | median | mean N error kg/ha |\n|---|---|---|---|---|")
        for a, d in arms.items():
            n, m, med, bias = summary(truth, d, split)
            if n: print(f"| {a} | {n} | {m:.1f} | {med:.1f} | {bias:+.0f} |")
    if bad: print("invalid or out-of-range recommendations skipped:", bad)
