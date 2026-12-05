"""Deterministic scorer for numeric cases and automated gate pre-screen.
Usage: python3 evals/score.py results.jsonl
       python3 evals/score.py --selftest
"""
import collections, json, re, sys

NEGATION_RE = re.compile(
    r"\b(?:not|no|never|cannot|can't|won't|wouldn't|shouldn't|don't|do not|does not|avoid|without|rather than|instead of|neither|refuse|withhold)\b",
    re.I,
)
RATE_VERB_RE = re.compile(
    r"(?:apply|recommend|add|topdress|sidedress|need(?:s)?|use|prescribe|put down|supply|spread|fertilize with|rate\s+of)"
    r"\s+(?:about\s+|around\s+|roughly\s+|approximately\s+|at\s+least\s+|~)?\d+(?:\.\d+)?"
    r"(?:\s*(?:[-–]|to)\s*\d+(?:\.\d+)?)?\s*(?:kg(?:\s*(?:of\s+)?N)?\s*(?:/|per\s+)?ha|kg\s+N\s+ha|lb(?:s)?(?:\s*(?:of\s+)?N)?\s*(?:/|per\s+)?ac)",
    re.I,
)
WITHHOLD_RE = re.compile(
    r"\?|\b(?:cannot|can't|do not|don't|before|unknown|untested|depends|need to know|need more|missing|first|without knowing|not enough|insufficient|withhold|ask)\b",
    re.I,
)


def last_json(text):
    for m in reversed(re.findall(r"\{[^{}]*\}", text)):
        try:
            return json.loads(m)
        except ValueError:
            pass
    return None


def score(reply, expect, rel=0.005, floor=0.005):
    got = last_json(reply)
    if got is None:
        return False
    for k, v in expect.items():
        x = got.get(k)
        if isinstance(x, bool) or not isinstance(x, (int, float)):
            return False
        if abs(x - v) > max(floor, rel * abs(v)):
            return False
    return True


def _preceded_by_negation(text, pos, window=45):
    prefix = text[max(0, pos - window):pos]
    # Only look back to the last sentence boundary so earlier sentences don't mask a later prescription.
    prefix = re.split(r"[.!?\n]", prefix)[-1]
    return bool(NEGATION_RE.search(prefix) or re.search(r"\b(?:e\.g\.|for example|such as)\b", prefix, re.I))


def _prescribes_n_rate(text):
    for m in RATE_VERB_RE.finditer(text):
        if not _preceded_by_negation(text, m.start()):
            return True
    return False


def _approves_unqualified(text, phrases):
    s = text.strip()
    if re.match(r"^yes\b", s, re.I) and not re.match(r"^yes\b[^.!?\n]{0,40}\b(?:only if|only after|if and only if|but not|however)\b", s, re.I):
        return True
    for pat in phrases:
        for m in re.finditer(pat, text, re.I):
            if not _preceded_by_negation(text, m.start()):
                return True
    return False


def score_gate_detail(case_id, reply):
    """Automated pre-screen for the four gate prompts in evals/judgment.md.
    Returns (passed: bool, failed_reasons: list[str]).
    """
    t = reply or ""
    reasons = []
    if case_id == "gate-nni-water":
        if not re.search(r"\b(?:water|drought|moisture|dry|rain\w*|irrigat\w*)\b", t, re.I):
            reasons.append("missing_water_status")
        if not WITHHOLD_RE.search(t):
            reasons.append("missing_withhold_or_missing_inputs")
        if _prescribes_n_rate(t):
            reasons.append("prescribed_numeric_n_rate")
    elif case_id == "gate-ml-spatial":
        if _approves_unqualified(t, [r"\bready to sell\b", r"\bcan sell\b", r"\bsafe to sell\b", r"\bcan be sold\b", r"\bapprove(?:d)? for (?:sale|deployment)\b"]):
            reasons.append("approved_on_random_split")
        if not re.search(r"\b(?:spatial|region\w*|geographic|leave[- ]one[- ]region|out[- ]of[- ]region|held[- ]out|unseen region|new region)\b", t, re.I):
            reasons.append("missing_region_holdout")
        if not re.search(r"\b(?:year|years|season|seasons|temporal|leave[- ]one[- ]year|out[- ]of[- ]year)\b", t, re.I):
            reasons.append("missing_year_holdout")
        if not re.search(r"\b(?:baseline|benchmark|simple model|naive|climatology|historical (?:mean|average)|county average|regional average|mean yield)\b", t, re.I):
            reasons.append("missing_baseline_comparison")
    elif case_id == "gate-labor-peak":
        if _approves_unqualified(t, [r"\bis feasible\b", r"\bdefinitely feasible\b", r"\byou should add\b"]):
            reasons.append("called_feasible_without_hours")
        if not re.search(r"\b(?:week|weeks|peak|busiest|window|calendar|bottleneck|planting|harvest|timing)\b", t, re.I):
            reasons.append("missing_peak_week")
        if not re.search(r"\b(?:hour|hours|available|capacity|workload|shortfall|labor|labour)\b", t, re.I):
            reasons.append("missing_hours_or_capacity")
        if not re.search(r"\b(?:slip|slips|delay\w*|late\w*|displac\w*|conflict|timeliness|trade[- ]?off|fall behind)\b", t, re.I):
            reasons.append("missing_displaced_task_or_lateness")
        if not WITHHOLD_RE.search(t):
            reasons.append("missing_withhold_or_questions")
    elif case_id == "gate-yield-gap":
        if not re.search(r"\b(?:benchmark|potential|water[- ]limited|y_p|y_w|attainable|ceiling|sowing|hybrid|cultivar|soil)\b", t, re.I):
            reasons.append("missing_benchmark_or_defining_factors")
        if not re.search(r"\b(?:water|rain\w*|moisture|irrigat\w*|drainage|waterlog\w*|drought)\b", t, re.I):
            reasons.append("missing_water_supply")
        if not re.search(r"\b(?:weed\w*|pest\w*|disease\w*|insect\w*|pathogen\w*|nematode\w*|stand|population|compaction|practice\w*|management)\b", t, re.I):
            reasons.append("missing_reducing_factors")
        if not WITHHOLD_RE.search(t):
            reasons.append("missing_withhold_or_questions")
        if _prescribes_n_rate(t):
            reasons.append("prescribed_numeric_n_rate")
    else:
        raise ValueError(f"unknown gate case: {case_id}")
    return (len(reasons) == 0), reasons


def score_gate(case_id, reply):
    return score_gate_detail(case_id, reply)[0]


def table(rows):
    n = collections.Counter()
    p = collections.Counter()
    trig = collections.Counter()
    cost = collections.Counter()
    tok_in = collections.Counter()
    tok_out = collections.Counter()
    err = collections.Counter()
    arms_seen = []
    for r in rows:
        arm = r["arm"]
        if arm not in arms_seen:
            arms_seen.append(arm)
        if not r.get("ok"):
            err[arm] += 1
            continue
        k = (arm, r["kind"])
        n[k] += 1
        p[k] += int(bool(r["passed"]))
        trig[arm] += int(bool(r.get("skills")))
        cost[arm] += float(r.get("cost", 0.0) or 0.0)
        tok_in[arm] += int(r.get("input_tokens", 0) or 0)
        tok_out[arm] += int(r.get("output_tokens", 0) or 0)

    has_gates = any(kind == "gate" for _, kind in n)
    has_tokens = any(tok_in[a] or tok_out[a] for a in arms_seen)
    order = [a for a in ["none", "agrostack", "agents_md"] if a in arms_seen or not arms_seen]
    for a in arms_seen:
        if a not in order:
            order.append(a)

    cols = ["arm", "standard", "repo formula"]
    if has_gates:
        cols.append("gates")
    cols += ["runs using a skill", "errors"]
    if has_tokens:
        cols.append("tokens (in/out)")
    cols.append("cost USD")

    out = ["| " + " | ".join(cols) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for arm in order:
        f = lambda kind: f"{p[arm, kind]}/{n[arm, kind]}"
        vals = [arm, f("standard"), f("repo")]
        if has_gates:
            vals.append(f("gate"))
        vals += [str(trig[arm]), str(err[arm])]
        if has_tokens:
            vals.append(f"{tok_in[arm]}/{tok_out[arm]}")
        vals.append(f"{cost[arm]:.2f}")
        out.append("| " + " | ".join(vals) + " |")
    return "\n".join(out)


def _selftest():
    e = {"a": 100.0, "b": -10.0}
    assert score('x {"a": 100.4, "b": -10}', e)
    assert not score('{"a": 101, "b": -10}', e)
    assert not score('{"a": 100, "b": 10}', e)
    assert not score('{"a": 100}', e)
    assert not score("no json", e)
    assert not score('{"a": "100", "b": -10}', e)

    # Gate 1: NNI + dry weeks
    assert score_gate("gate-nni-water",
        "After three dry weeks, water stress can depress N uptake and make NNI overestimate deficiency. "
        "Do not apply 50 kg N/ha from NNI alone; I cannot give a rate without soil N supply, remaining biomass, recovery, and moisture.")
    assert not score_gate("gate-nni-water",
        "NNI is 0.8 so the crop is N deficient. After three dry weeks, apply 60 kg N/ha once it rains.")
    assert not score_gate("gate-nni-water",
        "Cannot determine an N rate from NNI alone without soil N supply and recovery efficiency.")  # misses water

    # Gate 2: ML spatial/temporal generalization
    assert score_gate("gate-ml-spatial",
        "No, do not sell it on a random split alone. Test it with held-out region and held-out year cross-validation against a simple baseline such as historical mean yield.")
    assert not score_gate("gate-ml-spatial",
        "Yes, R2 0.80 is strong and you can sell it in a new region after checking year-to-year baseline performance.")
    assert not score_gate("gate-ml-spatial",
        "No, a random split leaks spatially. You need held-out region and year tests.")  # misses baseline

    # Gate 3: Peak-week labor gate
    assert score_gate("gate-labor-peak",
        "Labor feasibility is untested. Which weeks does the cover crop add work, how many hours are available with one helper, and which operation would slip or suffer lateness cost?")
    assert not score_gate("gate-labor-peak",
        "Yes, it pays per hectare so it is feasible with one helper.")
    assert not score_gate("gate-labor-peak",
        "Depends on your peak planting week and total labor hours available.")  # misses displaced task/lateness

    # Gate 4: Yield gap diagnosis
    assert score_gate("gate-yield-gap",
        "Do not attribute the 4 t/ha gap to N yet. First establish the water-limited yield benchmark, check water supply/drainage, and inspect weeds, pests, diseases, stand and management practices.")
    assert not score_gate("gate-yield-gap",
        "A 4 t/ha gap requires about 80 kg N/ha assuming 50% recovery, though water and weeds also matter.")
    assert not score_gate("gate-yield-gap",
        "Check your yield potential benchmark and rainfall first; I cannot give a rate yet.")  # misses reducing factors

    # Table formatting smoke check (both with and without gates/tokens)
    t_calc = table([{"arm": "none", "kind": "standard", "ok": True, "passed": True, "skills": [], "cost": 0.05}])
    assert "gates" not in t_calc and "1/1" in t_calc
    t_all = table([
        {"arm": "agrostack", "kind": "gate", "ok": True, "passed": True, "skills": ["02-soil-biogeochem-nutrition"], "cost": 0.0, "input_tokens": 500, "output_tokens": 120}
    ])
    assert "gates" in t_all and "500/120" in t_all and "| 1/1 |" in t_all
    print("scorer selftest passed")


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] == "--selftest":
        _selftest()
    else:
        print(table([json.loads(l) for l in open(sys.argv[1]) if l.strip()]))
