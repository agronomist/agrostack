"""Ask each setup for an at-planting N rate via direct APIs or `claude -p`. Costs model usage.
   python3 -I evals/nrate/run.py OUTDIR AGROSTACK_REPO --backend anthropic --model M [--split dev] [--trials 3] [--limit N]
   python3 -I evals/nrate/run.py OUTDIR AGROSTACK_REPO --backend claude-cli --model M [--budget 0.5]
"""
import argparse, json, pathlib, re, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import run as runner  # noqa: E402


def parse_n_rate(text):
    for m in reversed(re.findall(r'\{\s*"n_kg_ha"[^{}]*\}', text or "")):
        try:
            val = json.loads(m).get("n_kg_ha")
            if not isinstance(val, bool) and isinstance(val, (int, float)):
                return float(val)
        except ValueError:
            pass
    return None


def main():
    ap = argparse.ArgumentParser(description="Run at-planting corn N benchmark across arms.")
    ap.add_argument("out"); ap.add_argument("repo")
    ap.add_argument("--backend", choices=["claude-cli", "anthropic", "openai", "gemini"], default="claude-cli")
    ap.add_argument("--model", required=True)
    ap.add_argument("--split", default="dev", choices=["dev", "test"])
    ap.add_argument("--arms", nargs="+", choices=runner.ARMS, default=runner.ARMS)
    ap.add_argument("--trials", type=int, default=3)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--budget", type=float, default=0.5)
    ap.add_argument("--max-tokens", type=int, default=2048)
    ap.add_argument("--max-turns", type=int, default=8)
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--base-url")
    ap.add_argument("--api-key-env")
    ap.add_argument("--input-cost-per-m", type=float)
    ap.add_argument("--output-cost-per-m", type=float)
    a = ap.parse_args()

    out, repo = pathlib.Path(a.out), pathlib.Path(a.repo).resolve()
    if a.backend != "claude-cli" and not a.base_url:
        a.base_url = runner.DEFAULT_BASE_URLS[a.backend]
    runner.SKILLS_DIR = (repo / ".agent" / "skills").resolve()
    api_key = runner.resolve_api_key(a.backend, a.api_key_env)
    catalog = runner.load_skill_catalog()

    truth = json.loads((out / "truth.json").read_text(encoding="utf-8"))
    cases = [c for c in json.loads((out / "inputs.json").read_text(encoding="utf-8"))
             if truth[c["case"]]["split"] == a.split][:a.limit]
    rec_path = out / f"recs_{a.split}.jsonl"
    with rec_path.open("w", encoding="utf-8") as f:
        for arm in a.arms:
            for c in cases:
                for t in range(a.trials):
                    q = (
                        "Recommend one nitrogen fertilizer rate (kg N/ha), all applied at planting, to maximize profit "
                        "at corn $0.158/kg and N $0.88/kg. Allowed range 0-315. Data known at planting:\n"
                        + json.dumps({k: v for k, v in c.items() if k != "case"})
                        + '\nEnd with one line of JSON only: {"n_kg_ha": number}'
                    )
                    # Pass as kind="gate" so runner sends q verbatim without adding a duplicate JSON instruction.
                    r = runner.run_one({"id": c["case"], "kind": "gate", "prompt": q}, arm, catalog, a, api_key)
                    n = parse_n_rate(r["reply"]) if r["ok"] else None
                    row = {
                        "arm": arm, "case": c["case"], "trial": t, "backend": a.backend, "model": a.model,
                        "n_kg_ha": n, "ok": r["ok"], "skills": r["skills"],
                        "input_tokens": r["input_tokens"], "output_tokens": r["output_tokens"],
                        "cost": r["cost"], "stderr": r["stderr"],
                    }
                    f.write(json.dumps(row) + "\n")
                    f.flush()
                    print(arm, c["case"], t, n if r["ok"] else f"ERROR: {r['stderr'][:80]}")
    subprocess.run([sys.executable, "-I", str(HERE / "score.py"), str(out), str(rec_path)], check=False)


if __name__ == "__main__":
    main()
