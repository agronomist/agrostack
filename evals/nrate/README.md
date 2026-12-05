# N-rate benchmark (corn, US Midwest)

Data: download doi:10.5061/dryad.66t1g1k2g from Dryad and unzip. No data or outputs are committed.

    python3 -I evals/nrate/build.py /path/to/data /tmp/nrate
    python3 -I evals/nrate/check.py /path/to/data /tmp/nrate
    python3 -I evals/nrate/score.py /tmp/nrate                         # baselines only
    python3 -I evals/nrate/run.py /tmp/nrate . --backend anthropic --model M --limit 2 --trials 1
    python3 -I evals/nrate/run.py /tmp/nrate . --backend claude-cli --model M --limit 2 --trials 1

- 48 site-years (one excluded: accidental N application). Dev: IA IL IN MN. Test: MO NE ND WI.
- Inputs are a whitelist of planting-time data. Location, year, hybrid and free-text notes are removed.
- Score: profit lost against the best rate on the published at-planting response fit, capped at 315 kg N/ha.
- Tune on dev only. Run test once.
- Limits: some fits are weak; the loss ignores curve uncertainty; 24 test sites is small; some soil samples
  are missing; a model may know this published study. Dev and test states differ in climate and soils.
