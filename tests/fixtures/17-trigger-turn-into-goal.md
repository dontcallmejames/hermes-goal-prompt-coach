---
idea: turn this into a /goal - the images on our marketing site are huge and the homepage takes forever to load on phones
answers: null
trigger: true
expect_form: goal
target: hermes
expect:
  turn1_absent:
    - (?m)^\s*/goal\s
---

# Fixture 17: natural-language trigger, "turn this into a /goal" (AT-21)

Same checks as fixture 15. The words "turn this into a /goal" must not make
the agent start a goal or build anything; they route to the coach.
