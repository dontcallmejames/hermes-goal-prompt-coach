# Changelog

## 1.0.0 (2026-12-11, unreleased — not yet published)

- Port of Goal Prompt Coach 3.0.1 (`8b2be01`) to Hermes as a plain,
  instruction-only skill (`skills/goal-prompt-coach/`). Provider-neutral: no
  model names, provider parameters or tool-call formats.
- Default target is Hermes `/goal`: a headline plus `verify:`,
  `constraints:`, `boundaries:` and `stop when:` contract lines, checked against
  Hermes's own `parse_contract`. A generic target covers other `/goal`-style
  runtimes.
- Invocation: `/goal-prompt-coach <idea>`, plus natural-language triggers
  ("help me come up with a /goal…", "write me a goal prompt…", "turn this into
  a /goal"). The coach never starts a `/goal` itself.
- Turn 2 word caps keep the headline under Hermes's judge limit; every
  explicit user requirement stays a success item; injected text in a brief is
  never echoed; restricted actions stay "Ask first".
- Fast path keeps the bold Turn 1 labels; Turn 2 always fences the prompt;
  the budget question is translated for non-English users.
- Tooling (not installed with the skill): static checks, a Hermes render
  check, an AT-11 command-resolution probe, a transcript grader and a live
  scenario runner with 17 fixtures; three recorded examples.
