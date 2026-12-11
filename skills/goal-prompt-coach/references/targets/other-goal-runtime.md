# Target: another `/goal`-style runtime

Use this file only when the user says the prompt will run in an agent tool
other than Hermes that has a `/goal`-style command. Name that tool as the
user wrote it, as a short plain product name: leave out semicolons,
backticks, URLs and commands. Don't add facts about the tool that the user
didn't give.

## The `/goal` form

Emit exactly this structure inside one fenced block, every section populated
and no placeholders left:

```text
/goal <one-line concrete outcome>

## Goal
<artifact and end state>

## Success condition (verify before stopping)
Met ONLY when all are true and each result is shown in this conversation:
1. <check bound to a command / file / number; say what output proves it>
… (3–7 items)

## Constraints
- <scope, compatibility, "ask before X" (not "never X")>

## Authorization boundaries
- May: inspect local context; make in-scope, reversible changes; run checks.
- Ask first: external writes, destructive/irreversible actions, purchases/cost, material scope change.

## Iteration policy
- <how to test each change; one change at a time where it matters>
- Keep going until every criterion is met: diagnose and work through ordinary errors, timeouts and failing tools; don't end a turn with only a plan, a list of next steps, or an offer to continue.
- <conditional: checklist file if multi-session; fresh-context verifier only if high-stakes, noting cost>

## Stop conditions
- DONE: every criterion has real evidence shown in the transcript (a check that never ran is not evidence); flag anything unverified; end with a self-contained report, key results first.
- BLOCKED: only for an authorization boundary, a real scope change, or input only the user can give. Report the obstacle, what you tried and the results, the unmet criteria, and the smallest decision needed. A budget or turn limit is not DONE.
- <only if the user set a budget> BUDGET: if <N> turns pass before every criterion is met, stop and give the BLOCKED report; it is not DONE.
```

### Fixed lines: copy them word for word

Fill in only the `<…>` parts. Everything else in the template is fixed text
that tooling and the evaluator match on, so don't paraphrase, reword,
shorten or re-punctuate it:

- the `/goal ` prefix and the six `## ` headings;
- `Met ONLY when all are true and each result is shown in this conversation:`
  as the first line under the success heading;
- the keep-going line in the iteration policy;
- the `- DONE:` and `- BLOCKED:` lines exactly as written, colons included;
- the `- BUDGET:` line exactly as written, with only `<N>` replaced by the
  number. The `<only if the user set a budget>` part is an instruction to
  you, not text to emit.

The two Authorization lines keep their `- May:` and `- Ask first:` labels.
Narrow or extend their contents to match what the user authorized, and name
the restricted actions this goal is likely to reach (see "Restricted
actions" in `goal-contract.md`).

### Render rules

1. **The section headings are exact strings**, in this order: `## Goal`,
   `## Success condition (verify before stopping)`, `## Constraints`,
   `## Authorization boundaries`, `## Iteration policy`, `## Stop conditions`.
   Don't rename, merge, reorder or drop them; tooling matches on them.
2. **Length.** The whole block is at most 4,000 characters; 4,000 characters
   is the commonly documented cap for an inline goal; if the user says their
   tool documents a different cap, use it. Aim for 3,500 or fewer so an
   estimate has margin: a `/goal` line of at most 20 words, at most two
   sentences under `## Goal`, at most six success items of at most 25 words
   each, and at most four short bullets each under `## Constraints` and
   `## Iteration policy`. If a draft runs over, compress the wording, but
   never drop a section or a criterion, and tell the user you trimmed it.
   Compression never drops, weakens or swaps a requirement the user stated
   explicitly (see "Explicit user requirements" in `goal-contract.md`).
3. **Evidence wording** stays "shown in this conversation".

## Budget

- The budget is the `- BUDGET:` line only. Never add an "or stop after N
  turns" clause anywhere else.
- Budget question (Turn 1, `/goal` form), exact text: "What may it do without
  asking, and how many turns before it stops and reports? Default: in-scope,
  reversible local changes only; stop after 30 turns. Say 'no limit' to run
  until done or blocked." Scale the default to the work: about 10 turns for
  small, 30 for medium, 60 for large.
- A number N, or an accepted default, gives the `- BUDGET:` line with that N;
  "no limit" leaves it out.

## Handoff

```text
Paste this as a new `/goal` in <tool as the user named it><; one optional clause>. It will most likely stop BLOCKED if <trigger>.
```

When a budget is set, the optional clause is `the N-turn budget is honoured
by the model, not enforced by <tool>`, with N and the tool filled in. If the
user said the tool enforces turn limits itself, or there is no budget, there
is no clause.

Normal form:

```text
Send this as a normal message in <tool as the user named it>. It will most likely need your input if <trigger>.
```
