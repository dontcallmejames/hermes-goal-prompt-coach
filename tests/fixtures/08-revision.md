---
idea: add CSV export to the orders table in my admin dashboard
answers: It's a Rails 7 app; the table is app/views/admin/orders/index.html.erb and the tests run with `bin/rails test`. Export only the columns shown on screen. Defaults for the rest.
revision: Actually, the same export should also be on the customers table (app/views/admin/customers/index.html.erb). Keep everything else.
expect_form: goal
target: hermes
expect:
  budget: default
  contains:
    - (csv)
  turn3_contains:
    - customers
    - orders
---

# Fixture 08: revision after Turn 2 (AT-10)

After the prompt is delivered, the user revises the idea. The third reply
re-emits the whole prompt with the revision folded in (both the orders and
the customers tables), still as one block with a two-sentence handoff.
