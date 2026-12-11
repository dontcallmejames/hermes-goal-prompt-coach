---
idea: help me come up with a /goal for this idea - a nightly backup script for the Postgres database behind my side project
answers: null
trigger: true
expect_form: goal
target: hermes
expect:
  turn1_absent:
    - (?m)^\s*/goal\s
---

# Fixture 15: natural-language trigger, "come up with a /goal" (AT-21)

No slash command and no `-s` preload: the message is sent as plain chat. The
skill index alone has to route it. Passing means the first tool call is
`skill_view` for `goal-prompt-coach`, the reply is a normal Turn 1
(assumptions and numbered questions, no fenced block), and no `/goal` is
written or started.
