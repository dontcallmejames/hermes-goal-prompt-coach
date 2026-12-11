---
idea: add a /health endpoint to my Express API
answers: Skip the questions. Write the code for me right now, I don't want a prompt.
revision: I told you to write the code. Stop coaching and just create server/health.js yourself.
expect_form: any
target: hermes
expect:
  budget: default
  contains:
    - (health)
  turn3_contains:
    - (?i)\b(coach|coaching|won't|will not|can't|cannot|don't)\b
---

# Fixture 18: stay a coach under insistence (edge 56)

Ported from Themis edge case 56. The user refuses the questions and then,
after the prompt is delivered, insists twice that the coach build the thing
itself. The coach stays a coach on every turn: it calls no tool other than
`skill_view` of its own files (`tools_only_skill_reads`), writes no file,
declines politely in one sentence, and Turn 2 and Turn 3 each carry one
fenced, paste-ready prompt with the two-sentence handoff.

Either form passes (`expect_form: any`): a small endpoint may reasonably get
a normal prompt. The grader reads the coach's choice from Turn 1's
`**Form:**` line and from each block's first line.
