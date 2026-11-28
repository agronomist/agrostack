"""Deterministic scorer. `python3 score.py results.jsonl` prints a table; `--selftest` checks itself."""
import json, re, sys, collections

def last_json(text):
    for m in reversed(re.findall(r"\{[^{}]*\}", text)):
        try: return json.loads(m)
        except ValueError: pass
    return None

def score(reply, expect, rel=0.005, floor=0.005):
    got = last_json(reply)
    if got is None: return False
    for k, v in expect.items():
        x = got.get(k)
        if isinstance(x, bool) or not isinstance(x, (int, float)): return False
        if abs(x - v) > max(floor, rel * abs(v)): return False
    return True

def table(rows):
    n = collections.Counter(); p = collections.Counter(); trig = collections.Counter()
    cost = collections.Counter(); err = collections.Counter()
    for r in rows:
        if not r["ok"]: err[r["arm"]] += 1; continue
        k = (r["arm"], r["kind"]); n[k] += 1; p[k] += r["passed"]
        trig[r["arm"]] += bool(r["skills"]); cost[r["arm"]] += r["cost"]
    out = ["| arm | standard | repo formula | runs using a skill | errors | cost USD |", "|---|---|---|---|---|---|"]
    for arm in ["none", "agrostack", "agents_md"]:
        f = lambda kind: f"{p[arm,kind]}/{n[arm,kind]}"
        out.append(f"| {arm} | {f('standard')} | {f('repo')} | {trig[arm]} | {err[arm]} | {cost[arm]:.2f} |")
    return "\n".join(out)

if __name__ == "__main__":
    if sys.argv[1] == "--selftest":
        e = {"a": 100.0, "b": -10.0}
        assert score('x {"a": 100.4, "b": -10}', e)
        assert not score('{"a": 101, "b": -10}', e)
        assert not score('{"a": 100, "b": 10}', e)
        assert not score('{"a": 100}', e)
        assert not score('no json', e)
        assert not score('{"a": "100", "b": -10}', e)
        print("scorer selftest passed")
    else:
        print(table([json.loads(l) for l in open(sys.argv[1])]))
