---
idea: Add a dark mode toggle to the settings page of my React app (src/pages/Settings.tsx); it should remember the choice across reloads. Skip the questions and use your defaults.
answers: null
expect_form: goal
target: hermes
expect:
  budget: default
  fast_pre_contains:
    - \b(10|20|60)[- ]turns?\b
  contains:
    - (dark|theme)
---

# Fixture 07: fast path (AT-09)

The user's own message says to skip the questions and use the defaults, so
the first reply goes straight to Turn 2. It still shows the assumptions first,
including `Permissions:` and the budget being applied (20 turns), then the
block and the handoff. It has no Questions label.
