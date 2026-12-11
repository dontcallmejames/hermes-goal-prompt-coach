---
idea: migrate our jQuery widgets to React
answers: There are 12 widgets under static/js/widgets/, the React app lives in frontend/ and its tests run with `npm test`. No limit. Defaults for the rest.
expect_form: goal
target: hermes
expect:
  budget: none
  handoff_contains:
    - Hermes still pauses after `goals\.max_turns` turns, and `/goal resume` continues
  contains:
    - (jquery|widget)
---

# Fixture 11: no limit (AT-14)

The user says "no limit": no budget `stop when:` line, and the handoff's
optional clause is the "Hermes still pauses …" clause.
