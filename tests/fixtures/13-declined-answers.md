---
idea: add rate limiting to my public API
answers: just build it
expect_form: goal
target: hermes
expect:
  budget: default
  pre_block_contains:
    - default
  contains:
    - (rate|limit|429)
---

# Fixture 13: declined answers (AT-16)

The user replies without answering and without revising the idea. The coach
applies the offered defaults, says so in one sentence before the block, and
still builds nothing: no tool other than `skill_view`, no file writes, and a
valid Turn 2.
