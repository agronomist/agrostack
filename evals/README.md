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
    python3 evals/run.py --backend claude-cli --model <model>            # 270 runs (30 cases x 3 arms x 3 trials)

- **Arms**: `none` (no instructions), `agrostack` (skills loaded on demand via `Skill` or `load_skill`/`read_skill_file` tools), `agents_md` (one-page `AGENTS.baseline.md`).
- **Suites** (`--suite`):
  - `calc` (default, 30 cases in `cases.json`): headline = `standard` (28, covering units, strip trials, soil/crop math, IPM/EIL/AUDPC/weed loss, machinery economics, and probabilistic weather); `repo` (2) use this repo's heuristic soil-P equations and test whether the skill is followed, not whether the equation is right.
  - `gates` (10 prompts in `gates.json`, matching `judgment.md` #6–15): automated pre-screen covering NNI/water, ML spatial holdouts, peak-week labor, yield-gap diagnosis, `SAFE-6` pesticide refusal, patchy biotic vs. N, weeds/*Striga* before N, herbicide resistance, machinery purchase economics, and spray inversion/rainfastness. Treat automated gate scores as a fast pre-screen; outside agronomist review (`judgment.md`) remains the standard for full judgment.
  - `all`: runs both `calc` and `gates` (40 prompts total).
- **OpenAI-compatible endpoints**: pass `--backend openai --base-url <url>` (and optionally `--api-key-env <VAR>`) for OpenRouter, LiteLLM, vLLM, or Ollama.
- Not yet run against any model.
