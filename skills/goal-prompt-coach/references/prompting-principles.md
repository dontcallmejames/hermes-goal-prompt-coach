# Prompting principles for emitted prompts

Neutral rules for writing the prompt the coach delivers. Runtime behaviour
lives in `targets/*.md`.

Reviewed: 2026-12-10. **Live docs prevail.** Runtimes change faster than this
file. When the current official documentation for the runtime disagrees with
anything here, follow the documentation. Dated facts belong only in the
target files, which carry their own verification date.

## Outcome over steps

State the end state and how it will be checked, not a procedure. A goal
prompt should read like a spec: what gets produced, what "done" looks like,
and what must not change. Give the context that makes the outcome concrete
(the real stack, the existing files, the current measured value), so the
executor has something to align to and measure against.

## State each boundary once

Say each constraint and each authorization boundary once, in its place.
Repeating blanket safety or approval language adds noise and makes it harder
to tell which rules carry weight. Phrase hard limits as "ask before X" rather
than "never X", so the executor stops and asks instead of refusing or working
around the rule.

## Brevity

Every line should help the executor reach a verifiable outcome. One
well-aimed sentence that states a principle steers better than ten bullets
that list its cases. Don't use shouted emphasis; plain instructions are
followed better than shouted ones, and over-prescription tends to make output
worse, not better.

## Bounded autonomy

Within the authorized scope the executor may make reasonable, reversible
assumptions instead of stopping to ask; it asks only about a real blocker or
an action that needs authorization.

## Evidence over reasoning

Ask for observable artifacts: commands run, their output, files changed,
before/after values, decisions made. Don't ask the executor to explain its
thinking, show its chain of thought or echo its reasoning in the response;
it can trigger refusals or worse output, and it isn't evidence anyway.
Require the executor to say plainly when a check failed, didn't run or
couldn't be done, rather than leaving it out. A check must exercise the
change: a syntax-only check, or a check command that failed to start, is not
evidence. A comparison is evidence only
when its baseline was captured first (a saved file or the pre-change
commit, not bare `git diff`), its after side is captured at the end, it
compares the actual fields the user protected, and its passing result is
stated. An observation is
evidence only when it is of the real thing (a screen reader's spoken text,
not the ARIA markup) and saved to a named file. Keep what the user
explicitly asked for, and only that: a shorter prompt may lose words, not
requirements, and it gains no unrequested checks.

## Leave tools and method to the runtime

Name the outcome, the checks and the boundaries; let the executor choose the
tools and the route. Don't require a particular tool or multi-agent workflow,
and don't assume one exists, unless the user specifically needs a capability
the runtime currently supports. Never require or advise a particular model,
reasoning setting or mode.

## Structure

Use the exact block from the target file, populated, with no placeholders. A
predictable structure is easy for the executor to follow and easy for a
person, or an evaluator, to audit.
