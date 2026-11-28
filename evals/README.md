# Evals

    python3 evals/build_cases.py
    python3 evals/score.py --selftest
    python3 evals/run.py --model <model> --limit 2 --trials 1   # smoke test
    python3 evals/run.py --model <model>                        # 180 runs

Arms: no instructions, agrostack skills, one-page AGENTS baseline.
Headline = `standard` cases (18). `repo` cases (2) use this repo's own equations, so they
only show the skill is followed, not that the equation is right.
These are mostly calculation checks. Agronomic judgment is in `judgment.md`.
Not yet run against any model.
