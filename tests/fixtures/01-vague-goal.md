---
idea: make my app faster
answers: Next.js. The /dashboard route is the slow one, LCP is about 4.1s in Lighthouse. Get it under 2.5s. Don't change the API or swap frameworks. Defaults for the rest.
expect_form: goal
target: hermes
expect:
  budget: default
  turn1_contains:
    - (measur|metric|baseline|prove|how .{0,40}know)
  contains:
    - (LCP|Largest Contentful Paint)
    - (2\.5 ?s|2500)
  handoff_absent:
    - max_turns
---

# Fixture 01: vague goal (AT-03)

A vague idea with no evaluable target. The answers are example 01's answers.
"Defaults for the rest" accepts the offered turn-budget default, which for
Hermes medium work is 20 turns. The render must carry the budget `stop when:`
line with 20, and because N equals Hermes's default `goals.max_turns`, the
handoff has no `max_turns` clause.
