"""Ask each setup for an at-planting N rate with `claude -p`. Costs model usage. Not run by build/score.
   python3 -I run.py OUTDIR AGROSTACK_REPO --model M [--split dev] [--trials 3] [--limit N] [--budget 0.5]"""
import argparse, json, pathlib, re, shutil, subprocess, tempfile
ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("repo"); ap.add_argument("--model", required=True)
ap.add_argument("--split", default="dev", choices=["dev","test"]); ap.add_argument("--trials", type=int, default=3)
ap.add_argument("--limit", type=int); ap.add_argument("--budget", type=float, default=0.5)
a = ap.parse_args(); out, repo = pathlib.Path(a.out), pathlib.Path(a.repo).resolve()
truth = json.loads((out/"truth.json").read_text())
cases = [c for c in json.loads((out/"inputs.json").read_text()) if truth[c["case"]]["split"] == a.split][:a.limit]
with (out/f"recs_{a.split}.jsonl").open("w") as f:
    for arm in ["none", "agrostack", "agents_md"]:
        for c in cases:
            for t in range(a.trials):
                with tempfile.TemporaryDirectory() as d:          # truth.json is never copied in
                    d = pathlib.Path(d)
                    if arm == "agrostack": shutil.copytree(repo/".agent"/"skills", d/".claude"/"skills")
                    if arm == "agents_md": shutil.copy(repo/"evals"/"AGENTS.baseline.md", d/"CLAUDE.md")
                    q = ("Recommend one nitrogen fertilizer rate (kg N/ha), all applied at planting, to maximize profit "
                         "at corn $0.158/kg and N $0.88/kg. Allowed range 0-315. Data known at planting:\n"
                         + json.dumps({k: v for k, v in c.items() if k != "case"})
                         + '\nEnd with one line of JSON only: {"n_kg_ha": number}')
                    p = subprocess.run(["claude","-p",q,"--model",a.model,"--output-format","json",
                        "--setting-sources","project","--strict-mcp-config","--tools","Read,Skill",
                        "--allowedTools","Read,Skill","--max-budget-usd",str(a.budget)],
                        cwd=d, capture_output=True, text=True, timeout=600)
                n = None
                try: n = json.loads(re.findall(r'\{\s*"n_kg_ha"[^{}]*\}', json.loads(p.stdout)["result"])[-1])["n_kg_ha"]
                except Exception: pass
                f.write(json.dumps({"arm": arm, "case": c["case"], "trial": t, "model": a.model, "n_kg_ha": n}) + "\n"); f.flush()
                print(arm, c["case"], t, n)
subprocess.run(["python3", "-I", str(pathlib.Path(__file__).resolve().parent/"score.py"), str(out), str(out/f"recs_{a.split}.jsonl")])
