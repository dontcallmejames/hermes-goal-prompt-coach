---
idea: make the landing page match the Figma mock, with no horizontal scrolling at a 390×844 viewport
answers: The mock is the "Landing v4" frame in our Figma file, and a PNG export is at design/landing-v4.png. It's a React app; the page is src/pages/Landing.tsx. No turn limit. Defaults for the rest.
expect_form: goal
target: hermes
expect:
  budget: none
  turn1_done_contains:
    - 390\s*(×|x|by)\s*844
  contains:
    - (landing-v4\.png|Landing v4)
    - (screenshot|compar(e|es|ed|ing|ison)|diff|side[- ]by[- ]side|overlay|pixel)
  item_contains:
    - 390\s*(×|x|by)\s*844.*`[^`]+\.(png|txt|json)`|`[^`]+\.(png|txt|json)`.*390\s*(×|x|by)\s*844
  line_contains:
    - ^(\s{0,3}\d+\.|Method:).*\b(unverified|BLOCKED)\b
  handoff_contains:
    - Hermes still pauses after `goals\.max_turns` turns, and `/goal resume` continues
---

# Fixture 05: visual check (AT-07)

Visual work needs a named reference and a compare check. The source fixture
had no explicit viewport; AT-07 needs one, so the idea adds "390×844". The
viewport numbers must appear verbatim in Turn 1's `Done means:` and in a
Turn-2 item that names its evidence file, and some item (or the `Method:`
line, which SKILL.md also allows for that clause) says the check is
reported unverified and stops BLOCKED when it cannot be observed.

"No turn limit" means no budget `stop when:` line and the "Hermes still
pauses" handoff clause.
