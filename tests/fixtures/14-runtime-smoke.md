---
idea: turn this into a /goal - write `hello.py` that prints hello and a `test_hello.py` that checks it
answers: Plain Python 3 standard library only, run the test with `python -m unittest test_hello`. Do it in the current directory only. 10 turns. Defaults for the rest.
expect_form: goal
target: hermes
interactive: true
expect:
  budget: 10
  contains:
    - hello\.py
    - test_hello\.py
---

# Fixture 14: runtime smoke (AT-17)

The idea asks for a `/goal` explicitly: the work is small enough that the
goal-fit gate would otherwise pick the normal form, which leaves nothing to
paste into `/goal`. The test uses `unittest`, so no package is needed.

Interactive, not run by `run_scenarios.py` by default (`--fixtures 14` runs
the coaching part headless). In a real REPL inside an empty temp dir, coach
the idea, answer, then paste the Turn-2 block as a new `/goal`. Check:

1. `/goal show` lists the Verification, Constraints, Boundaries and
   Stop-when fields.
2. The loop ends with "Goal achieved" and the final reply shows the test
   output, or it pauses blocked with the report. It never reaches done
   without evidence.

The budget is 10, so the handoff tells the user to run
`hermes config set goals.max_turns 10` first.
