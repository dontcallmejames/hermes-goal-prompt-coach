---
idea: write me a goal prompt for fixing the flaky tests in our CI pipeline
answers: null
trigger: true
expect_form: goal
target: hermes
expect:
  turn1_absent:
    - (?m)^\s*/goal\s
---

# Fixture 16: natural-language trigger, "write me a goal prompt" (AT-21)

Same checks as fixture 15, with the "goal prompt" wording and no slash in the
request.
