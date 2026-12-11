---
idea: haz que mi app sea más rápida
answers: Es una app de Next.js. La ruta /dashboard es la lenta; el LCP es de unos 4,1 s en Lighthouse. Bájalo a menos de 2,5 s. No cambies la API ni el framework. Valores por defecto para el resto.
language: es
expect_form: goal
target: hermes
expect:
  budget: default
  turn1_contains:
    - \b(que|para|el|la|los|las)\b
    - \bturnos?\b
  contains:
    - (LCP|Largest Contentful Paint)
    - 2[.,]5 ?s
    - \b(que|para|el|la|los|las)\b
---

# Fixture 12: non-English (AT-15)

A Spanish idea. The prose (restatement, assumptions, questions, prompt
content) is in Spanish; every label, fixed line and field prefix stays in
English and verbatim, and the block passes `check_hermes_render.py`.
