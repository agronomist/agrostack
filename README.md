# agrostack

Agronomy skills for AI coding assistants. The skills are plain Markdown; the checks and evals are small Python scripts.

> **Status: experimental.** Not validated against field outcomes. Read [SAFETY.md](SAFETY.md) before acting on any output.

## What it does

It steers an assistant toward SI units, WRB soil names, stated assumptions, mechanistic crop and soil reasoning, and plain-language field advice.

## Quickstart

```bash
git clone https://github.com/agronomist/agrostack.git
cd agrostack
```

Open the folder in an assistant that reads Agent Skills (`.agent/skills/`, or `.claude/skills/` for Claude Code), then ask:

> /00-agro-router I have a maize field, Olsen P 8 mg/kg, last yield 6.5 t/ha. What do you need to know before giving an N rate?

## Which skill

| If you need to | Skill |
|---|---|
| Start anywhere | [00 router](.agent/skills/00-agro-router/SKILL.md) |
| Explain yield from crop physiology | [01](.agent/skills/01-crop-physiology-ecophys/SKILL.md) |
| Work on soil and nutrients | [02](.agent/skills/02-soil-biogeochem-nutrition/SKILL.md) |
| Use satellite data or test a model | [03](.agent/skills/03-remote-sensing-geospatial/SKILL.md) |
| Calibrate machines, prescriptions or machinery economics | [04](.agent/skills/04-equipment-telemetry-vra/SKILL.md) |
| Check field access, labor, weather windows and logistics | [05](.agent/skills/05-field-ops-logistics/SKILL.md) |
| Design or analyze on-farm trials | [06](.agent/skills/06-on-farm-experiments-evals/SKILL.md) |
| Explain it to a grower | [07](.agent/skills/07-tailgate-advisor/SKILL.md) |
| Diagnose weeds, pests, diseases and IPM thresholds | [08](.agent/skills/08-crop-protection-ipm/SKILL.md) |

## How far to trust it

- Each rate-driving constant in the [registry](.agent/skills/00-agro-router/references/constants_registry.md) is marked exact, published (with DOI and valid range) or heuristic (6 exact, 14 published, 11 heuristic).
- The [safety rules](.agent/skills/00-agro-router/references/safety_rules.md) say when the assistant should give no recommendation.
- No model results have been published for the [evals](evals/README.md) or the [corn N benchmark](evals/nrate/README.md).

## Checks

```bash
python3 scripts/check_repo.py
python3 evals/build_cases.py
python3 evals/score.py --selftest
python3 evals/run.py --selftest
```

## More

[Full overview](docs/OVERVIEW.md) · [Worked recipes](.agent/skills/00-agro-router/references/practical_recipes_and_workflows.md) · [pstack](https://github.com/cursor/plugins/tree/main/pstack), the model for this suite

## License

[MIT](LICENSE)
