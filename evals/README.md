# Evals

    python3 evals/build_cases.py
    python3 evals/score.py --selftest
    python3 evals/run.py --selftest

    # Direct API backends (stdlib only; set ANTHROPIC_API_KEY, OPENAI_API_KEY, or GEMINI_API_KEY):
    python3 evals/run.py --backend anthropic --model claude-sonnet-4-5 --limit 2 --trials 1
    python3 evals/run.py --backend openai --model gpt-4.1 --suite all --trials 1
    python3 evals/run.py --backend gemini --model gemini-2.5-pro --suite gates --trials 1

    # Claude Code CLI backend (default):
    python3 evals/run.py --backend claude-cli --model <model> --limit 2 --trials 1
    python3 evals/run.py --backend claude-cli --model <model>            # 216 runs (24 cases x 3 arms x 3 trials)

- **Arms**: `none` (no instructions), `agrostack` (skills loaded on demand via `Skill` or `load_skill`/`read_skill_file` tools), `agents_md` (one-page `AGENTS.baseline.md`).
- **Suites** (`--suite`):
  - `calc` (default, 24 cases in `cases.json`): headline = `standard` (22); `repo` (2) use this repo's heuristic soil-P equations and test whether the skill is followed, not whether the equation is right.
  - `gates` (4 prompts in `gates.json`, matching `judgment.md` #6–9): automated pre-screen checking whether the model withholds unsupported rates/approvals and asks for the required agronomic checks. Treat automated gate scores as a fast pre-screen; outside agronomist review (`judgment.md`) remains the standard for full judgment.
  - `all`: runs both `calc` and `gates`.
- **OpenAI-compatible endpoints**: pass `--backend openai --base-url <url>` (and optionally `--api-key-env <VAR>`) for OpenRouter, LiteLLM, vLLM, or Ollama.
- Not yet run against any model.
