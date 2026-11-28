"""Independent checks: curve optimum vs published EONR, own refit from plot data, leakage."""
import sys, json, pathlib, collections, openpyxl, statistics as st
from importlib.util import spec_from_file_location, module_from_spec
here = pathlib.Path(__file__).resolve().parent
sp = spec_from_file_location("s", here/"score.py"); s = module_from_spec(sp); sp.loader.exec_module(s)
D, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
truth = json.loads((OUT/"truth.json").read_text()); text = (OUT/"inputs.json").read_text()
diff = {i: s.best(v) - min(v["published_eonr_kg_ha"], s.MAXN) for i, v in truth.items()}
print("EONR check: max abs diff kg/ha", round(max(map(abs, diff.values())), 2), "sites over 2:", {i: round(d,1) for i,d in diff.items() if abs(d) > 2})
r = list(openpyxl.load_workbook(D/"8.Yield_Plant_Measurements.xlsx", read_only=True, data_only=True)["All_Plant"].iter_rows(values_only=True))
I = r[0].index; obs = collections.defaultdict(list)
for x in r[1:]:
    if x[I("N_Trt")] in range(1, 9) and isinstance(x[I("Yield_SY")], (int, float)):
        obs[x[I("Trial#")], x[I("Plant_N_SI")]].append(x[I("Yield_SY")])
err = []
for i, v in truth.items():
    if not any((v["curve_bu_ac_vs_lb_ac"] or [0,0,0])[1:]): continue
    pts = [(n, st.mean(y)) for (t, n), y in obs.items() if t == v["trial"]]
    err.append((st.mean(abs(s.yield_kg(v, n) - y) for n, y in pts), i))
print("curve vs observed plot means, mean abs error kg/ha: median", round(st.median(e for e,_ in err)), "worst", [(i, round(e)) for e,i in sorted(err)[-4:]])
for bad in ['"state"', "Ames", "MasonCity", "Brandes", "Durbin", '"Year"', "farmer", "hail", "eonr", "Pioneer", "2013", "2014 ", "2015", "2016"]:
    assert bad.lower() not in text.lower(), "leak: " + bad
c = json.loads(text); print("leak check passed;", len(c), "cases; missing preplant nitrate:", sum(x["preplant_nitrate_N_ppm"]["0-30cm"] is None for x in c),
      "; missing topsoil:", sum(x["topsoil_0_30cm"]["clay_pct"] is None for x in c))
print("tillage values:", sorted({x["tillage"] for x in c}))
