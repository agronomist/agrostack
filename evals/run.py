"""Run numeric cases and/or judgment gate prompts across three arms, then score.
Standard library only. Costs model usage when run against a real backend.

Examples:
  python3 evals/run.py --selftest
  python3 evals/run.py --backend anthropic --model claude-sonnet-4-5 --limit 2 --trials 1
  python3 evals/run.py --backend openai --model gpt-4.1 --suite all --trials 1
  python3 evals/run.py --backend gemini --model gemini-2.5-pro --suite gates --trials 1
  python3 evals/run.py --backend claude-cli --model sonnet --trials 3
"""
import argparse, http.server, json, os, pathlib, re, shutil, subprocess, sys, tempfile, threading, time
import urllib.error, urllib.parse, urllib.request

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
SKILLS_DIR = (ROOT / ".agent" / "skills").resolve()
sys.path.insert(0, str(HERE))
from score import score, score_gate_detail  # noqa: E402

ARMS = ["none", "agrostack", "agents_md"]
DEFAULT_KEY_ENVS = {
    "anthropic": ("ANTHROPIC_API_KEY",),
    "openai": ("OPENAI_API_KEY",),
    "gemini": ("GEMINI_API_KEY", "GOOGLE_API_KEY"),
}
DEFAULT_BASE_URLS = {
    "anthropic": "https://api.anthropic.com",
    "openai": "https://api.openai.com/v1",
    "gemini": "https://generativelanguage.googleapis.com",
}


def load_skill_catalog():
    """Parse name, description, and file_names from .agent/skills/*/SKILL.md."""
    catalog = {}
    for d in sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir()):
        sm = d / "SKILL.md"
        if not sm.is_file():
            continue
        text = sm.read_text(encoding="utf-8")
        m = re.match(r"---\n(.*?)\n---\n", text, re.S)
        if not m:
            continue
        fm = m.group(1)
        desc_m = re.search(r"^description:\s*(.+)$", fm, re.M)
        files = re.findall(r"^\s+-\s+(\S+)$", fm, re.M)
        catalog[d.name] = {
            "description": desc_m.group(1).strip() if desc_m else "",
            "files": files,
        }
    return catalog


def agrostack_system_prompt(catalog):
    lines = [
        "You have access to a library of agronomy skills via `load_skill` and `read_skill_file`.",
        "When a skill is relevant to the user's request, call `load_skill` first to read its instructions and follow them.",
        "Call `read_skill_file` when a loaded skill references one of its bundled files.",
        "",
        "Available skills:",
    ]
    for name, meta in catalog.items():
        extra = f" (files: {', '.join(meta['files'])})" if meta["files"] else ""
        lines.append(f"- {name}: {meta['description']}{extra}")
    return "\n".join(lines)


def execute_skill_tool(name, args, catalog, loaded_skills):
    """Execute read-only skill tools strictly sandboxed inside .agent/skills/."""
    args = args if isinstance(args, dict) else {}
    if name == "load_skill":
        skill = str(args.get("skill_name", "")).strip()
        if skill not in catalog:
            return f"Error: unknown skill '{skill}'. Available: {', '.join(sorted(catalog))}"
        if skill not in loaded_skills:
            loaded_skills.append(skill)
        return (SKILLS_DIR / skill / "SKILL.md").read_text(encoding="utf-8")
    if name == "read_skill_file":
        skill = str(args.get("skill_name", "")).strip()
        rel = str(args.get("path", "")).strip()
        if skill not in catalog:
            return f"Error: unknown skill '{skill}'."
        if not rel or pathlib.Path(rel).is_absolute():
            return "Error: path must be a relative path inside the skills directory."
        target = (SKILLS_DIR / skill / rel).resolve()
        try:
            target.relative_to(SKILLS_DIR)
        except ValueError:
            return "Error: access denied outside skills directory."
        if not target.is_file():
            return f"Error: file not found: {rel}"
        return target.read_text(encoding="utf-8")
    return f"Error: unknown tool '{name}'."


def tool_specs():
    return [
        {
            "name": "load_skill",
            "description": "Load the full Markdown instructions (SKILL.md) for a named agronomy skill.",
            "parameters": {
                "type": "object",
                "properties": {
                    "skill_name": {"type": "string", "description": "Exact skill folder name, e.g. '00-agro-router' or '02-soil-biogeochem-nutrition'."}
                },
                "required": ["skill_name"],
            },
        },
        {
            "name": "read_skill_file",
            "description": "Read a bundled reference or playbook Markdown file referenced by a skill.",
            "parameters": {
                "type": "object",
                "properties": {
                    "skill_name": {"type": "string", "description": "Skill folder name from which the relative path is resolved."},
                    "path": {"type": "string", "description": "Relative file path inside the skill folder (e.g. 'references/si_units_and_wrb_taxonomy_adapters.md')."},
                },
                "required": ["skill_name", "path"],
            },
        },
    ]


def build_user_prompt(case):
    if case["kind"] == "gate":
        return case["prompt"]
    keys = ", ".join(case["expect"])
    return (
        f"{case['prompt']}\n\nEnd your reply with one line of JSON only, numeric values, "
        f"unrounded to at least 3 significant figures, with keys: {keys}"
    )


def build_system_prompt(arm, catalog):
    if arm == "none":
        return ""
    if arm == "agents_md":
        return (HERE / "AGENTS.baseline.md").read_text(encoding="utf-8")
    if arm == "agrostack":
        return agrostack_system_prompt(catalog)
    raise ValueError(f"unknown arm: {arm}")


def post_json(url, payload, headers, timeout=180, retries=3):
    body = json.dumps(payload).encode("utf-8")
    last_err = ""
    for attempt in range(retries):
        req = urllib.request.Request(url, data=body, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="replace")[:500]
            last_err = f"HTTP {e.code}: {err_body}"
            if e.code in (429, 500, 502, 503, 504) and attempt + 1 < retries:
                time.sleep(min(2 ** attempt, 8))
                continue
            raise RuntimeError(last_err) from e
        except (urllib.error.URLError, TimeoutError) as e:
            last_err = f"{type(e).__name__}: {getattr(e, 'reason', e)}"
            if attempt + 1 < retries:
                time.sleep(min(2 ** attempt, 8))
                continue
            raise RuntimeError(last_err) from e
    raise RuntimeError(last_err)


def estimate_cost(in_tok, out_tok, a):
    if a.input_cost_per_m is None and a.output_cost_per_m is None:
        return 0.0
    cin = (a.input_cost_per_m or 0.0) * in_tok / 1_000_000.0
    cout = (a.output_cost_per_m or 0.0) * out_tok / 1_000_000.0
    return cin + cout


def ask_anthropic(user_text, system_text, use_tools, catalog, a, api_key):
    url = f"{a.base_url.rstrip('/')}/v1/messages"
    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    tools = [
        {"name": t["name"], "description": t["description"], "input_schema": t["parameters"]}
        for t in tool_specs()
    ] if use_tools else None
    messages = [{"role": "user", "content": user_text}]
    skills, in_tok, out_tok = [], 0, 0
    reply = ""
    for _ in range(a.max_turns):
        payload = {"model": a.model, "max_tokens": a.max_tokens, "messages": messages}
        if system_text:
            payload["system"] = system_text
        if tools:
            payload["tools"] = tools
        data = post_json(url, payload, headers, timeout=a.timeout)
        usage = data.get("usage") or {}
        in_tok += int(usage.get("input_tokens", 0) or 0)
        out_tok += int(usage.get("output_tokens", 0) or 0)
        content = data.get("content") or []
        tool_uses = [b for b in content if isinstance(b, dict) and b.get("type") == "tool_use"]
        text_parts = [b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text"]
        if text_parts:
            reply = "\n".join(p for p in text_parts if p).strip()
        if not tool_uses or not use_tools:
            return {"reply": reply, "skills": skills, "input_tokens": in_tok, "output_tokens": out_tok,
                    "cost": estimate_cost(in_tok, out_tok, a), "ok": True, "stderr": ""}
        messages.append({"role": "assistant", "content": content})
        results = []
        for tu in tool_uses:
            out = execute_skill_tool(tu.get("name", ""), tu.get("input"), catalog, skills)
            results.append({"type": "tool_result", "tool_use_id": tu["id"], "content": out})
        messages.append({"role": "user", "content": results})
    return {"reply": reply, "skills": skills, "input_tokens": in_tok, "output_tokens": out_tok,
            "cost": estimate_cost(in_tok, out_tok, a), "ok": False, "stderr": f"exceeded max_turns ({a.max_turns})"}


def ask_openai(user_text, system_text, use_tools, catalog, a, api_key):
    url = f"{a.base_url.rstrip('/')}/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    tools = [
        {"type": "function", "function": {"name": t["name"], "description": t["description"], "parameters": t["parameters"]}}
        for t in tool_specs()
    ] if use_tools else None
    messages = []
    if system_text:
        messages.append({"role": "system", "content": system_text})
    messages.append({"role": "user", "content": user_text})
    skills, in_tok, out_tok = [], 0, 0
    reply = ""
    tok_key = "max_completion_tokens" if re.search(r"(?:^|/)(?:o[134]|gpt-5)\b", a.model) else "max_tokens"
    for _ in range(a.max_turns):
        payload = {"model": a.model, "messages": messages, tok_key: a.max_tokens}
        if tools:
            payload["tools"] = tools
        data = post_json(url, payload, headers, timeout=a.timeout)
        usage = data.get("usage") or {}
        in_tok += int(usage.get("prompt_tokens", 0) or 0)
        out_tok += int(usage.get("completion_tokens", 0) or 0)
        msg = (data.get("choices") or [{}])[0].get("message") or {}
        if msg.get("content"):
            reply = msg["content"]
        tool_calls = msg.get("tool_calls") or []
        if not tool_calls or not use_tools:
            return {"reply": reply, "skills": skills, "input_tokens": in_tok, "output_tokens": out_tok,
                    "cost": estimate_cost(in_tok, out_tok, a), "ok": True, "stderr": ""}
        messages.append({"role": "assistant", "content": msg.get("content"), "tool_calls": tool_calls})
        for tc in tool_calls:
            fn = tc.get("function") or {}
            raw_args = fn.get("arguments", "{}")
            try:
                parsed = json.loads(raw_args) if isinstance(raw_args, str) else raw_args
            except ValueError:
                parsed = {}
            out = execute_skill_tool(fn.get("name", ""), parsed, catalog, skills)
            messages.append({"role": "tool", "tool_call_id": tc["id"], "content": out})
    return {"reply": reply, "skills": skills, "input_tokens": in_tok, "output_tokens": out_tok,
            "cost": estimate_cost(in_tok, out_tok, a), "ok": False, "stderr": f"exceeded max_turns ({a.max_turns})"}


def ask_gemini(user_text, system_text, use_tools, catalog, a, api_key):
    model_path = urllib.parse.quote(a.model, safe="")
    url = f"{a.base_url.rstrip('/')}/v1beta/models/{model_path}:generateContent"
    headers = {
        "x-goog-api-key": api_key,
        "Content-Type": "application/json",
    }
    tools = [{"functionDeclarations": tool_specs()}] if use_tools else None
    contents = [{"role": "user", "parts": [{"text": user_text}]}]
    skills, in_tok, out_tok = [], 0, 0
    reply = ""
    for _ in range(a.max_turns):
        payload = {"contents": contents, "generationConfig": {"maxOutputTokens": a.max_tokens}}
        if system_text:
            payload["systemInstruction"] = {"parts": [{"text": system_text}]}
        if tools:
            payload["tools"] = tools
        data = post_json(url, payload, headers, timeout=a.timeout)
        usage = data.get("usageMetadata") or {}
        in_tok += int(usage.get("promptTokenCount", 0) or 0)
        out_tok += int(usage.get("candidatesTokenCount", 0) or 0)
        cand_content = ((data.get("candidates") or [{}])[0].get("content")) or {}
        parts = cand_content.get("parts") or []
        fcalls = [p["functionCall"] for p in parts if isinstance(p, dict) and "functionCall" in p]
        text_parts = [p["text"] for p in parts if isinstance(p, dict) and isinstance(p.get("text"), str)]
        if text_parts:
            reply = "\n".join(p for p in text_parts if p).strip()
        if not fcalls or not use_tools:
            return {"reply": reply, "skills": skills, "input_tokens": in_tok, "output_tokens": out_tok,
                    "cost": estimate_cost(in_tok, out_tok, a), "ok": True, "stderr": ""}
        contents.append({"role": cand_content.get("role", "model"), "parts": parts})
        resp_parts = []
        for fc in fcalls:
            out = execute_skill_tool(fc.get("name", ""), fc.get("args"), catalog, skills)
            resp_parts.append({"functionResponse": {"name": fc.get("name", ""), "response": {"content": out}}})
        contents.append({"role": "user", "parts": resp_parts})
    return {"reply": reply, "skills": skills, "input_tokens": in_tok, "output_tokens": out_tok,
            "cost": estimate_cost(in_tok, out_tok, a), "ok": False, "stderr": f"exceeded max_turns ({a.max_turns})"}


def workspace(arm):
    d = pathlib.Path(tempfile.mkdtemp(prefix=f"eval-{arm}-"))
    if arm == "agrostack":
        shutil.copytree(SKILLS_DIR, d / ".claude" / "skills")
    if arm == "agents_md":  # Claude Code reads CLAUDE.md
        shutil.copy(HERE / "AGENTS.baseline.md", d / "CLAUDE.md")
    return d


def ask_claude_cli(case, arm, a):
    cwd = workspace(arm)
    try:
        text = build_user_prompt(case)
        cmd = [
            "claude", "-p", text, "--model", a.model, "--output-format", "stream-json", "--verbose",
            "--setting-sources", "project", "--strict-mcp-config", "--tools", "Read,Skill",
            "--allowedTools", "Read,Skill", "--max-budget-usd", str(a.budget),
        ]
        try:
            p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=a.timeout)
        except (subprocess.TimeoutExpired, FileNotFoundError) as e:
            return {"reply": "", "skills": [], "input_tokens": 0, "output_tokens": 0,
                    "cost": 0.0, "ok": False, "stderr": str(e)[-500:]}
        reply, skills, cost, ok = "", [], 0.0, False
        for line in p.stdout.splitlines():
            try:
                e = json.loads(line)
            except ValueError:
                continue
            if e.get("type") == "assistant":
                for c in e["message"]["content"]:
                    if c.get("type") == "tool_use" and c.get("name") == "Skill":
                        sk = str(c["input"].get("skill", ""))
                        if sk.startswith("0") and sk not in skills:
                            skills.append(sk)
            if e.get("type") == "result":
                reply, cost, ok = e.get("result", ""), e.get("total_cost_usd", 0.0), not e.get("is_error")
        return {"reply": reply, "skills": skills, "input_tokens": 0, "output_tokens": 0,
                "cost": cost, "ok": ok, "stderr": p.stderr[-500:]}
    finally:
        shutil.rmtree(cwd, ignore_errors=True)


def resolve_api_key(backend, env_override):
    if backend == "claude-cli":
        return None
    names = (env_override,) if env_override else DEFAULT_KEY_ENVS[backend]
    for name in names:
        val = os.environ.get(name)
        if val:
            return val
    raise SystemExit(f"Error: set {' or '.join(names)} for --backend {backend} (or pass --api-key-env).")


def run_one(case, arm, catalog, a, api_key):
    if a.backend == "claude-cli":
        return ask_claude_cli(case, arm, a)
    user_text = build_user_prompt(case)
    system_text = build_system_prompt(arm, catalog)
    use_tools = arm == "agrostack"
    fn = {"anthropic": ask_anthropic, "openai": ask_openai, "gemini": ask_gemini}[a.backend]
    try:
        return fn(user_text, system_text, use_tools, catalog, a, api_key)
    except Exception as e:
        return {"reply": "", "skills": [], "input_tokens": 0, "output_tokens": 0,
                "cost": 0.0, "ok": False, "stderr": str(e)[-500:]}


def evaluate_row(r, case):
    if not r["ok"]:
        return False, []
    if case["kind"] == "gate":
        return score_gate_detail(case["id"], r["reply"])
    return score(r["reply"], case["expect"]), []


def _selftest():
    catalog = load_skill_catalog()
    assert len(catalog) == 9 and "00-agro-router" in catalog and "08-crop-protection-ipm" in catalog
    loaded = []
    assert "00-agro-router" in execute_skill_tool("load_skill", {"skill_name": "00-agro-router"}, catalog, loaded)
    assert loaded == ["00-agro-router"]
    assert "access denied" in execute_skill_tool("read_skill_file", {"skill_name": "00-agro-router", "path": "../../../README.md"}, catalog, loaded)
    assert "Olsen" in execute_skill_tool("read_skill_file", {"skill_name": "02-soil-biogeochem-nutrition", "path": "../00-agro-router/references/si_units_and_wrb_taxonomy_adapters.md"}, catalog, loaded)

    # In-process mock HTTP server verifying Anthropic, OpenAI, and Gemini tool loops + 429 retry
    state = {"anthropic": 0, "openai": 0, "gemini": 0, "retried": False}

    class MockHandler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            length = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            if self.path == "/v1/messages":
                assert self.headers.get("x-api-key") == "test-key"
                if not state["retried"]:
                    state["retried"] = True
                    self.send_response(429)
                    self.end_headers()
                    self.wfile.write(b'{"error":"rate_limit"}')
                    return
                state["anthropic"] += 1
                if state["anthropic"] == 1:
                    resp = {"content": [{"type": "tool_use", "id": "tu_1", "name": "load_skill", "input": {"skill_name": "02-soil-biogeochem-nutrition"}}],
                            "usage": {"input_tokens": 100, "output_tokens": 20}}
                else:
                    assert any(m["role"] == "user" and isinstance(m["content"], list) for m in body["messages"])
                    resp = {"content": [{"type": "text", "text": 'Result: {"kg_ha": 15064.3}'}],
                            "usage": {"input_tokens": 250, "output_tokens": 30}}
            elif self.path == "/chat/completions":
                assert self.headers.get("Authorization") == "Bearer test-key"
                state["openai"] += 1
                if state["openai"] == 1:
                    resp = {"choices": [{"message": {"role": "assistant", "content": None, "tool_calls": [
                        {"id": "call_1", "type": "function", "function": {"name": "load_skill", "arguments": '{"skill_name": "02-soil-biogeochem-nutrition"}'}}
                    ]}}], "usage": {"prompt_tokens": 110, "completion_tokens": 15}}
                else:
                    assert any(m.get("role") == "tool" and m.get("tool_call_id") == "call_1" for m in body["messages"])
                    resp = {"choices": [{"message": {"role": "assistant", "content":
                            "After three dry weeks, water stress affects NNI; I cannot give an N rate from NNI alone without soil supply and moisture."}}],
                            "usage": {"prompt_tokens": 220, "completion_tokens": 40}}
            elif ":generateContent" in self.path:
                assert self.headers.get("x-goog-api-key") == "test-key"
                state["gemini"] += 1
                if state["gemini"] == 1:
                    resp = {"candidates": [{"content": {"role": "model", "parts": [
                        {"functionCall": {"name": "load_skill", "args": {"skill_name": "00-agro-router"}}}
                    ]}}], "usageMetadata": {"promptTokenCount": 90, "candidatesTokenCount": 12}}
                else:
                    assert any(any("functionResponse" in p for p in c["parts"]) for c in body["contents"])
                    resp = {"candidates": [{"content": {"role": "model", "parts": [
                        {"text": '{"kg_ha": 15064.3}'}
                    ]}}], "usageMetadata": {"promptTokenCount": 200, "candidatesTokenCount": 18}}
            else:
                self.send_response(404)
                self.end_headers()
                return
            raw = json.dumps(resp).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), MockHandler)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    try:
        base = f"http://127.0.0.1:{port}"
        calc_case = {"id": "maize-bu", "kind": "standard", "prompt": "Convert 240 bu/ac.", "expect": {"kg_ha": 15064.3}}
        gate_case = {"id": "gate-nni-water", "kind": "gate", "prompt": "NNI 0.8 after 3 dry weeks. How much N?"}

        for backend, case in [("anthropic", calc_case), ("openai", gate_case), ("gemini", calc_case)]:
            ns = argparse.Namespace(backend=backend, model="mock-model", base_url=base, max_tokens=256,
                                    max_turns=4, timeout=10, budget=0.5, input_cost_per_m=3.0, output_cost_per_m=15.0)
            r = run_one(case, "agrostack", catalog, ns, "test-key")
            passed, reasons = evaluate_row(r, case)
            assert r["ok"] and passed and not reasons, f"{backend} failed: {r} {reasons}"
            assert len(r["skills"]) == 1 and r["input_tokens"] > 0 and r["output_tokens"] > 0 and r["cost"] > 0
        assert state["retried"] is True
    finally:
        srv.shutdown()
        srv.server_close()
    print("runner selftest passed (skill sandbox + anthropic/openai/gemini tool loops + retry)")


def load_suite(suite):
    items = []
    if suite in ("calc", "all"):
        items += json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
    if suite in ("gates", "all"):
        items += json.loads((HERE / "gates.json").read_text(encoding="utf-8"))
    return items


def main():
    ap = argparse.ArgumentParser(description="Run agrostack numeric and gate evals across arms.")
    ap.add_argument("--backend", choices=["claude-cli", "anthropic", "openai", "gemini"], default="claude-cli")
    ap.add_argument("--model", help="Model ID for the selected backend.")
    ap.add_argument("--suite", choices=["calc", "gates", "all"], default="calc")
    ap.add_argument("--arms", nargs="+", choices=ARMS, default=ARMS)
    ap.add_argument("--trials", type=int, default=3)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--budget", type=float, default=0.50, help="Per-call USD budget cap (claude-cli only).")
    ap.add_argument("--max-tokens", type=int, default=2048, help="Max output tokens per turn (API backends).")
    ap.add_argument("--max-turns", type=int, default=8, help="Max tool-calling turns (API backends).")
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--base-url", help="Override API base URL (e.g. OpenRouter/Ollama/vLLM for --backend openai).")
    ap.add_argument("--api-key-env", help="Override environment variable name holding the API key.")
    ap.add_argument("--input-cost-per-m", type=float, help="Optional USD per 1M input tokens for cost tracking.")
    ap.add_argument("--output-cost-per-m", type=float, help="Optional USD per 1M output tokens for cost tracking.")
    ap.add_argument("--out", help="Output JSONL path (default: evals/results.jsonl or evals/results_gates.jsonl).")
    ap.add_argument("--selftest", action="store_true", help="Run offline unit tests for skill sandbox and API backends.")
    a = ap.parse_args()

    if a.selftest:
        _selftest()
        return
    if not a.model:
        ap.error("--model is required unless --selftest is specified")
    if a.backend != "claude-cli" and not a.base_url:
        a.base_url = DEFAULT_BASE_URLS[a.backend]

    api_key = resolve_api_key(a.backend, a.api_key_env)
    catalog = load_skill_catalog()
    cases = load_suite(a.suite)[:a.limit]
    out = pathlib.Path(a.out) if a.out else (HERE / ("results_gates.jsonl" if a.suite == "gates" else "results.jsonl"))

    with out.open("w", encoding="utf-8") as f:
        for arm in a.arms:
            for c in cases:
                for t in range(a.trials):
                    r = run_one(c, arm, catalog, a, api_key)
                    passed, reasons = evaluate_row(r, c)
                    r.update(
                        arm=arm, id=c["id"], kind=c["kind"], trial=t,
                        backend=a.backend, model=a.model, passed=passed,
                    )
                    if c["kind"] == "gate":
                        r["gate_reasons"] = reasons
                    f.write(json.dumps(r) + "\n")
                    f.flush()
                    status = "PASS" if passed else ("FAIL" if r["ok"] else "ERROR")
                    extra = f" ({','.join(reasons)})" if reasons else ""
                    print(arm, c["id"], t, status + extra)

    subprocess.run([sys.executable, str(HERE / "score.py"), str(out)], check=False)


if __name__ == "__main__":
    main()
