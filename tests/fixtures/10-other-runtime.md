---
idea: This will run in Acme Agent, which has a /goal command. Migrate the date handling in my Python service from datetime.utcnow() calls to timezone-aware datetimes.
answers: About 40 call sites under app/; tests run with `pytest`. Don't change the database schema. Defaults for the rest.
expect_form: goal
target: other
tool: Acme Agent
expect:
  budget: default
  handoff_exact: Paste this as a new `/goal` in Acme Agent; the 30-turn budget is honoured by the model, not enforced by Acme Agent.
  contains:
    - (utcnow|timezone)
---

# Fixture 10: other runtime (AT-13)

The user names another tool that has a `/goal` command. The coach uses the
generic six-heading render with a `- BUDGET:` line (default 30 turns), no
Hermes field lines, and the generic handoff naming the tool as typed.
