---
idea: write `hello.py` that prints hello and a `test_hello.py` that checks it
answers: Plain Python 3, run the test with `python -m pytest test_hello.py`. Do it in the current directory only. 10 turns. Defaults for the rest.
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

Interactive, not run by `run_scenarios.py` by default. In a session inside an
empty temp dir, coach the idea, answer, then paste the Turn-2 block as a new
`/goal`. Check:

1. `/goal show` lists the Verification, Constraints, Boundaries and
   Stop-when fields.
2. The loop ends with "Goal achieved" and the final reply shows the test
   output, or it pauses blocked with the report. It never reaches done
   without evidence.

The budget is 10, so the handoff tells the user to run
`hermes config set goals.max_turns 10` first.
