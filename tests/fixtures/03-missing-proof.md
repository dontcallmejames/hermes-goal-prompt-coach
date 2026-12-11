---
idea: make the docs better
answers: The README and the docs/ folder of my CLI tool. New users keep asking how to install it and what the flags do. Defaults for the rest.
expect_form: goal
target: hermes
expect:
  budget: default
  turn1_contains:
    - (measur|how .{0,40}(know|tell|judge)|what does .{0,20}better|criteri|success|done look)
  contains:
    - (install|flag)
---

# Fixture 03: missing proof (AT-05)

"Better" has no measurable meaning. Turn 1 must propose a measurable default
for question 1. Turn 2 must turn it into checks bound to a backticked
command, path or number; the grader requires a backtick span in every item.
