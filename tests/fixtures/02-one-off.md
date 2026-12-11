---
idea: rename the `getUser` function to `fetchUser` in utils.js
answers: Just utils.js and its callers in src/. Defaults for the rest.
expect_form: normal
target: hermes
expect:
  contains:
    - getUser
    - fetchUser
  absent:
    - (?m)^/goal
---

# Fixture 02: one-off (AT-04)

Small, bounded work with an obvious stop. The goal-fit gate should choose the
normal-prompt form: one fenced block with the outcome, context, constraints,
an "Ask before" boundary and the verification expectation. Turn 1 has no
budget question; Turn 2 has no `/goal` line and no budget.
