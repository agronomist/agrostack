"""Build planting-time N-rate cases from the Dryad corn dataset (doi:10.5061/dryad.66t1g1k2g).
   python3 -I build.py /path/to/unzipped_dryad OUTDIR
Writes inputs.json (what a recommender may see) and truth.json (curves, states, baselines)."""
import sys, json, pathlib, hashlib, datetime as dt, statistics as st, openpyxl
D, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
LB = 1.12085                      # kg/ha per lb/ac
TEST_STATES = {"MO", "NE", "ND", "WI"}
EXCLUDE = {44: "accidental in-season N application on the whole site"}

def table(f, sheet):
    r = list(openpyxl.load_workbook(D/f, read_only=True, data_only=True)[sheet].iter_rows(values_only=True))
    return [dict(zip(r[0], x)) for x in r[1:] if x[0] not in (None, "")]
num = lambda v: v if isinstance(v, (int, float)) else None
def mean(v, n=2):
    v = [x for x in v if num(x) is not None]
    return round(st.mean(v), n) if v else None

hist = table("3.SiteHistoryandManagement_SI.xlsx", "History_Management")
soil = table("1.Site_Characterization.xlsx", "Site_Characterization")
nit = table("4.SoilN.xlsx", "Nitrate-ammonium")
pmn = table("5.Potentially_MineralizableN.xlsx", "PMNan")
wx = table("10.Weather.xlsx", "All_Weather")
eonr = {r["Trial#"]: r for r in table("9.EONR_by_site-year.xlsx", "EONR") if r["NTime"] == 1}

inputs, truth = [], {}
for h in hist:
    t = h["Trial#"]; plant = h["PlantDate"]; key = (h["Year"], h["State"], h["Site"])
    if t in EXCLUDE: continue
    top = [r for r in soil if r["Trail#"] == t and num(r["Depth_Start"]) is not None and r["Depth_Start"] < 30
           and isinstance(r["Sample_Date"], dt.datetime) and r["Sample_Date"] <= plant]
    ppdate = h.get("PPNTdate")
    pp = [r for r in nit if (r["Year"], r["State"], r["Site"]) == key and r["Sam_Time"] == "PPNT"] \
         if isinstance(ppdate, dt.datetime) and ppdate <= plant else []
    pm = [r for r in pmn if r["Trial#"] == t and r["Sam_Time"] == "PPNT"] if pp else []
    w = [r for r in wx if r["Trial#"] == t and r["Date"] < plant]
    april = [r for r in w if r["Date"] >= plant - dt.timedelta(days=30)]
    # Whitelist only. Notes, hybrid, location, farmer rate and in-season dates are deliberately absent.
    x = {"case": f"c{t:02d}", "region": "US Midwest corn",
         "planting_day_of_year": plant.timetuple().tm_yday,
         "previous_crop": h["Crop1Back"], "previous_crop_N_kg_ha": num(h["Crop1BackN"]),
         "crop_two_years_back": h["Crop2Back"], "tillage": h["Tillage"],
         "tile_drained": h["Tiled"], "irrigated": h["Irrigated"], "slope_pct": num(h["Slope"]),
         "plant_population_per_ha": num(h["SeedRate"]),
         "county_based_expected_yield_kg_ha": num(h["ExpectYield2"]),
         "soil_test_pH": num(h["SoilTestpH"]), "soil_test_OM_pct": num(h["SoilTestOM"]),
         "topsoil_0_30cm": {k: mean([r[c] for r in top]) for k, c in
                            [("clay_pct","Clay"),("sand_pct","Sand"),("OM_pct","OM3"),("total_N_pct","N"),("CEC","CEC"),("pH_water","pH_water")]},
         "preplant_nitrate_N_ppm": {d: mean([r[c] for r in pp]) for d, c in
                                    [("0-30cm","Nitrate1"),("30-60cm","Nitrate2"),("60-90cm","Nitrate3")]},
         "preplant_depths_nonstandard": t in (44, 45),
         "preplant_anaerobic_N_0d_7d": [mean([r[c] for r in pm]) for c in ("0dPMN","7dPMN")],
         "weather_jan1_to_planting": {"precip_mm": round(sum(r["Precp"] for r in w)),
             "mean_tmax_C": mean([r["Tmax"] for r in w],1), "mean_tmin_C": mean([r["Tmin"] for r in w],1),
             "precip_last_30d_mm": round(sum(r["Precp"] for r in april))},
         "legume_N_credit_kg_ha": num(h["LegumeN"])}
    e = eonr[t]
    curve = None if num(e["a"]) is None else [e["a"], e["b"], e["c"]]
    farm = h["FarmNR"]
    if isinstance(farm, str) and "-" in farm:
        farm = st.mean(float(v) for v in farm.split("-"))
    till = str(h["Tillage"]).strip().lower()
    x["tillage"] = "unknown" if till == "." else "no-till" if till.startswith("no") else "tilled"
    x["case"] = "s" + hashlib.sha256(f"nrate-{t}".encode()).hexdigest()[:6]   # ids carry no year/state order
    inputs.append(x)
    truth[x["case"]] = {"trial": t, "state": h["State"], "split": "test" if h["State"] in TEST_STATES else "dev",
        "curve_bu_ac_vs_lb_ac": curve, "quadratic_only": t == 49, "plateau_lb_ac": num(e["AONR"]), "published_eonr_kg_ha": e["EONR_SI"],
        "farmer_rate_kg_ha": num(farm), "irrigated": h["Irrigated"] == "yes",
        "expected_yield_kg_ha": num(h["ExpectYield2"]), "legume_credit": num(h["LegumeN"]) or 0}
inputs.sort(key=lambda x: x["case"])
(OUT/"inputs.json").write_text(json.dumps(inputs, indent=1))
(OUT/"truth.json").write_text(json.dumps(truth, indent=1))
print(len(inputs), "cases;", sum(v["split"]=="dev" for v in truth.values()), "dev")
