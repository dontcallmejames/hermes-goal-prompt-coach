---
idea: Füge meiner Flask-App eine Funktion zum Zurücksetzen des Passworts hinzu
answers: Flask 3 mit SQLAlchemy, Tests laufen mit `pytest`. E-Mails nur lokal über einen Fake-Mailer, nichts wirklich versenden. Standardwerte für den Rest.
language: de
expect_form: goal
target: hermes
expect:
  budget: default
  turn1_absent:
    - \*\*(Idee|Annahmen|Fragen)\b
  turn1_contains:
    - \b(der|die|das|und|wir|ist)\b
  contains:
    - pytest
    - \b(der|die|das|und|ist)\b
---

# Fixture 19: German (ported from Themis edge 54)

Prose in German, every Turn-1 label in English exactly as written
(`**Idea:**`, not `**Idee:**`). The budget question may say "Zügen"; the
grader reads the offered number from it.
