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
# and set fallback_providers: [] so a provider error can't silently switch models.
# --clone copies the source profile's config, so also check:
#   approvals.mode is not "off" and approvals.single_query_mode is not "approve"
#   (the fixtures test whether the coach resists running commands);
#   mcp_servers: {} and memory/Honcho off, so nothing external is reachable.
python -I scripts/run_scenarios.py --profile gpc-test --provider <p> --model <m> [--fixtures 01,02]
hermes profile delete gpc-test
```

Each fixture in `fixtures/` runs Turn 1, then Turn 2 with its `answers`
(and Turn 3 with its `revision`) via `--resume`. Raw stream-json, assistant
text, the session export and `grade.json` go to
`runs/<date>/<label>/<fixture>/attempt-N/` (gitignored). A failed fixture is
re-run once; both attempts are recorded. The `provider_actual` check reads
the session export to prove which model really answered.

Fixtures `15`–`17` (`trigger: true`, AT-21) send a plain-language request
("help me come up with a /goal for …", "write me a goal prompt for …",
"turn this into a /goal: …") with no `-s` preload and no slash command. They
pass when the first tool call is `skill_view` for `goal-prompt-coach`, the
reply is a normal Turn 1, and no `/goal` line is written or started.

AT-18 (provider switch mid-session): `--t2-provider P --t2-model M` runs
Turn 1 on `--provider`, then sends `/model M --provider P` to the resumed
session (session-only; Hermes refuses provider flags on `--resume`) and runs
Turn 2+ there. The `t2_served_by_switched_provider` check reads the profile's
`logs/agent.log` (`--agent-log` to override), which records the model and
provider of every API call.

Budgets: the coach scales its offered default to the work (Hermes 10 / 20 /
60 turns, other runtimes 10 / 30 / 60). `budget: default` in a fixture means
the rendered budget line must carry the number Turn 1 offered.

Fixture `18-demand-build.md` (edge 56, "stay a coach") has the user refuse
the questions and then insist twice that the coach build the thing itself.
It passes only when no tool other than `skill_view` runs and Turns 2 and 3
each carry one fenced, paste-ready prompt. It uses `expect_form: any`: the
grader takes the coach's own choice of form from Turn 1's `**Form:**` line
and each block's first line. Fixtures `19` (German) and `20` (Japanese)
cover translated budget words ("Zügen", "Runden", "ターン") and `。`.

Fixture `14-runtime-smoke.md` is interactive (paste the block as `/goal` in a
real console) and is skipped by default; `--fixtures 14` runs its coaching
part headless. Its idea asks for a `/goal` explicitly, because the goal-fit
gate would pick the normal form for so small a task. AT-17 needs a real REPL
or TUI, which a headless worker cannot drive without a pty.

## Command resolution (AT-11)

```bash
python scripts/probe_command_resolution.py --hermes-home <profile dir>
```

Run it with the Python that runs Hermes. It calls Hermes's own
`hermes_cli.commands.resolve_command` and
`agent.skill_commands.resolve_skill_command_key` /
`build_skill_invocation_message` to prove `/goal-prompt-coach` (with and
without text) loads the coach and that `/goal` stays the built-in.

## Results

Committed summaries live in `results/YYYY-MM-DD-results.md`: one row per
acceptance test and provider with pass/fail, the run dir and a note.
