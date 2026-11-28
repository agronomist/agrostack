"""Run every case under three arms with `claude -p`, then score. Costs model usage.
   python3 evals/run.py --model <model> [--trials 3] [--limit N] [--budget 0.50]
"""
import argparse, json, pathlib, shutil, subprocess, tempfile
from score import score
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent
ARMS = ["none", "agrostack", "agents_md"]

def workspace(arm):
    d = pathlib.Path(tempfile.mkdtemp(prefix=f"eval-{arm}-"))
    if arm == "agrostack":
        shutil.copytree(ROOT/".agent"/"skills", d/".claude"/"skills")
    if arm == "agents_md":   # Claude Code reads CLAUDE.md
        shutil.copy(HERE/"AGENTS.baseline.md", d/"CLAUDE.md")
    return d

def ask(prompt, cwd, a):
    keys = ", ".join(prompt["expect"])
    text = (f"{prompt['prompt']}\n\nEnd your reply with one line of JSON only, numeric values, "
            f"unrounded to at least 3 significant figures, with keys: {keys}")
    cmd = ["claude","-p",text,"--model",a.model,"--output-format","stream-json","--verbose",
           "--setting-sources","project","--strict-mcp-config","--tools","Read,Skill",
           "--allowedTools","Read,Skill","--max-budget-usd",str(a.budget)]
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=600)
    reply, skills, cost, ok = "", [], 0.0, False
    for line in p.stdout.splitlines():
        try: e = json.loads(line)
        except ValueError: continue
        if e.get("type") == "assistant":
            skills += [c["input"].get("skill") for c in e["message"]["content"]
                       if c.get("type") == "tool_use" and c.get("name") == "Skill"
                       and str(c["input"].get("skill","")).startswith("0")]
        if e.get("type") == "result":
            reply, cost, ok = e.get("result",""), e.get("total_cost_usd",0.0), not e.get("is_error")
    return {"reply": reply, "skills": skills, "cost": cost, "ok": ok, "stderr": p.stderr[-500:]}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True); ap.add_argument("--trials", type=int, default=3)
    ap.add_argument("--limit", type=int); ap.add_argument("--budget", type=float, default=0.50)
    a = ap.parse_args()
    cases = json.loads((HERE/"cases.json").read_text())[:a.limit]
    out = HERE/"results.jsonl"
    with out.open("w") as f:
        for arm in ARMS:
            for c in cases:
                for t in range(a.trials):
                    cwd = workspace(arm)
                    try:
                        r = ask(c, cwd, a)
                    finally:
                        shutil.rmtree(cwd, ignore_errors=True)
                    r.update(arm=arm, id=c["id"], kind=c["kind"], trial=t, model=a.model,
                             passed=r["ok"] and score(r["reply"], c["expect"]))
                    f.write(json.dumps(r)+"\n"); f.flush()
                    print(arm, c["id"], t, "PASS" if r["passed"] else ("FAIL" if r["ok"] else "ERROR"))
    subprocess.run(["python3", str(HERE/"score.py"), str(out)])
