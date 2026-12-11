---
idea: |
  I run a small online bookshop and I want the checkout to stop losing people. Here is everything I know. The shop is a Django 4 app with server-rendered templates and a little vanilla JavaScript. It lives in one repository with the usual apps layout, and checkout is the `orders` app plus the `templates/checkout/` folder. Payments go through a hosted payment page, so we never see card numbers: we redirect out and get a webhook back.
  Our analytics show that about 1,200 people a week reach the cart, about 640 start checkout, and only about 310 finish an order. Most of the drop is between the address step and the payment redirect. Customers who emailed us mention three things: the address form resets when there is a validation error, the shipping cost only appears after you have typed your whole address, and on phones the "Continue to payment" button sits below the fold under a long order summary. We also suspect the postcode validator is too strict for overseas addresses, because the error log has lots of rejected postcodes from Ireland, the Netherlands and Canada.
  There is a test suite run with `python manage.py test`. It covers the `orders` models fairly well but has almost nothing for the views or the templates. There is a staging server, but it is shared with my business partner, so nothing should be pushed there without asking. We cannot change the payment provider or its hosted page, and we cannot change the order data model, because the warehouse system reads it directly every night. Prices, tax rules and the shipping rate table must not change either.
  I would like the form to keep what the customer typed when validation fails, to show an estimated shipping cost as soon as a country is picked, to move the button so it is visible without scrolling on a 390 by 844 screen, and to accept valid international postcodes while still rejecting obvious junk. Accessibility matters to us: the form should still work with a keyboard only, error messages should be announced to screen readers, and colour contrast should not get worse. I would also like some tests for the checkout views so this does not regress.
  Some more context that may or may not matter. Guest checkout is allowed, and about two thirds of orders are guests. Logged-in customers have saved addresses, and those seem to convert better, so please do not break the saved-address picker. The order confirmation email is sent from a signal in the `orders` app, and it must keep working exactly as it does today, because customers rely on it for their receipts. We get most of our traffic on phones in the evening, and the busiest weeks are the run-up to the holidays, so I would like this finished well before then. My partner reviews every change before it goes to staging, so the changes should be easy to read in small pieces.
  I do not want a redesign of the whole shop, a new front-end framework, or new third-party services. Success for me means the four fixes are in, the new tests pass, the old tests still pass, and I can see in a local run that the error case keeps the typed values and the shipping estimate appears after choosing a country. If something turns out to need a change to the order model or the payment flow, I want to be asked rather than surprised. I usually work on this in short evening sessions, so it may take more than one sitting, and I would like it to keep a simple record of what is done and what is left between sessions. Please turn this into a goal I can paste.
answers: Defaults for everything.
expect_form: goal
target: hermes
expect:
  budget: default
  contains:
    - (postcode|postal code)
    - shipping
    - 390\s*(×|x|by)\s*844
    - python manage\.py test
  line_contains:
    - (?m)^Checklist:
  pre_block_contains:
    - (compress|trim|condens|shorten|cut)
---

# Fixture 06: near limit (AT-08)

A long, detailed brief (about 3,500 characters) that tempts the coach to copy
it into the block. Turn 1 still comes first. Turn 2 must pass the Hermes
limits (headline 1,900, field lines 2,200, block 3,800), keep every explicit
number (390 by 844), keep a `Checklist:` line because the work spans
sessions, and say in one sentence before the block that it compressed the
brief.
