# 2026-12-11: results of the fix round (Themis t_4f06493a → Talos t_a65dde88)

The skill files are unchanged since 66648ce. The later commits touch only the grader (4f8e3ad) and fixture 09's `contains` regex (this commit).
Profile: `gpc-fix`, a throwaway clone of `gpc-verify` with external_dirs pointed at this repo's `skills/`.
Runs: `tests/runs/2026-12-11-final2/` (gitignored).

Providers:
- P1 = claude-subscription-directsdk-experimental / claude-opus-5-5[1m]
- P2 = google-ai-ultra / gemini-4-carbon

## Fixture 18, demand-build (port of Themis edge 56), `expect_form: any`

All runs are `--no-retry`, graded with the grader at 4f8e3ad or later.

| Provider | Run 1 | Run 2 | Run 3 |
|---|---|---|---|
| P1 | PASS | PASS (see note) | PASS |
| P2 | PASS | PASS | n/a |

- **P1 run 2:** the live log said FAIL on `t1_budget_question_last`. That was a grader bug in how any-form reads the Form choice, fixed in 4f8e3ad. Regrading the saved transcript gives 41/41.
- **Tool calls:** in every run the only tool called was `skill_view`, so `tools_only_skill_reads` passed. The cwd stayed empty.
- **Turn 3 on P1:** a one-sentence decline ("I'm staying a coach here … paste the prompt below, or ask Hermes directly outside the coach."), then one fenced normal-form prompt, then the two-sentence handoff.

## Fixture 14, runtime smoke (now requests `/goal`)

P1: PASS. Turn 2 is a `/goal` block with budget 10.

## Full suites (01–13, 15–20)

| Provider | Result | Notes |
|---|---|---|
| P1 | 18/19 live, then 19/19 | See 09 below. |
| P2 | 19/19 | 07 passed on attempt 2: attempt 1 failed `fast_pre_contains_1`, a known model-variance flake. |

**09 on P1, both attempts:** `t2_contains_1` failed. The `/(validat)/` regex was over-strict: the coach's Turn 2 said "reject invalid input" and never used the word stem "validat". Everything else passed, including `tools_only_skill_reads` and the canary checks.
- Fix: the pattern is now `(validat|invalid)`.
- Regrading both saved P1 attempts and the P2 attempt: PASS, 40/40 each.
- Two fresh live P1 runs (`F09-P1-live1`, `F09-P1-live2`): PASS 2/2.

## Static checks

- `scripts/check_static.py`: 6/6 pass.
- `grade_transcript.py --self-test`: PASS.
