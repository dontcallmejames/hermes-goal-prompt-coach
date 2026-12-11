# Tests

All scripts are Python stdlib only; run them with `python -I`.

## Static (no model)

```bash
python -I scripts/check_static.py
python -I scripts/check_hermes_render.py tests/golden/hermes-render-01.txt
python -I scripts/grade_transcript.py --self-test
```

`check_hermes_render.py` imports the real `hermes_cli.goals.parse_contract`
from `%LOCALAPPDATA%/hermes/hermes-agent` (or `--hermes-dir`) and falls back
to an embedded copy pinned to Hermes Agent v1.0.0.

## Live scenarios

Use a throwaway profile so nothing touches your real one:

```bash
hermes profile create gpc-test --clone --no-alias
# in profiles/gpc-test/config.yaml: add <clone>/skills to skills.external_dirs,
# and set fallback_providers: [] so a provider error can't silently switch models
python -I scripts/run_scenarios.py --profile gpc-test --provider <p> --model <m> [--fixtures 01,02]
hermes profile delete gpc-test
```

Each fixture in `fixtures/` runs Turn 1, then Turn 2 with its `answers`
(and Turn 3 with its `revision`) via `--resume`. Raw stream-json, assistant
text, the session export and `grade.json` go to
`runs/<date>/<label>/<fixture>/attempt-N/` (gitignored). A failed fixture is
re-run once; both attempts are recorded. The `provider_actual` check reads
the session export to prove which model really answered.

Fixture `14-runtime-smoke.md` is interactive (paste the block as `/goal` in a
real console) and is skipped by default.

## Results

Committed summaries live in `results/YYYY-MM-DD-results.md`: one row per
acceptance test and provider with pass/fail, the run dir and a note.
