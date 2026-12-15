# Changelog

## Unreleased (docs and test tooling only; the skill itself is unchanged)

- `plugin.json` (Agent Plugins v1 portable manifest) so the repo installs as a
  Hermes plugin that bundles the skill (`hermes plugins validate`: passed).
- SKILL.md tags move from `metadata.hermes.tags` to a top-level `tags:` list.
  Agent Plugins v1 requires `metadata` to be a flat string map, and the
  plugin loader skipped the skill otherwise. Hermes reads both forms.
- README Install leads with the GitHub skill install and explains the plugin
  install's namespaced command.
- Listed on the Hermes Marketplace (official plugin catalog, community tier).
  README adds the Marketplace link, `hermes plugins install goal-prompt-coach`,
  and a banner (`docs/media/banner.png`, also the catalog card image).
- README links the Claude Code / Codex edition
  ([claude-goal-prompt-coach](https://github.com/dontcallmejames/claude-goal-prompt-coach)).
- Four more recorded examples: research with cited sources (04), a small CLI
  with tests as proof (05), a multi-session jQuery to React migration (06), and
  asking in plain words with no slash command (07).
- `run_scenarios.py`: a resumed turn repeats turn 1's skill-preload choice, so
  plain-chat trigger fixtures with answers can run turn 2 (Hermes refuses `-s`
  on `--resume` for a session launched without it).

## 1.0.1 (2026-12-11)

- The assumption label `Authorization:` is now `Permissions:` (Argus SEC-05):
  Hermes' secret redactor masked the text after `Authorization:` as if it
  were an HTTP header, so the line showed as `***`.
- Fixture 07 accepts "20-turn" as well as "20 turns".
- README: tip on Gemini occasionally reading a file before loading the skill
  (advisory AT-20; harmless, the coach still only returns a prompt).
- **Stay a coach under insistence** (Themis edge 56): on every turn, even
  after "stop coaching and just do it yourself", the coach calls no tool but
  `skill_view` of its own files, writes no file, declines in one sentence and
  re-emits the paste-ready prompt (or points to asking Hermes directly
  outside the coach). A demand to build is not a revision. Tool use is
  narrowed to `skill_view` only, read-only tools included.
- Labels stay English in every language (`**Idea:**`, never `**Idee:**`).
- Fixture 14 asks for a `/goal` explicitly (and uses `unittest`), so AT-17
  has a block to paste. New fixtures: 18 stay-a-coach (`expect_form: any`),
  19 German, 20 Japanese.
- Grader: `expect_form: any`; turn budgets in German ("Zügen", "Runden"),
  Japanese ("ターン") and other languages; sentences split at `。`; fixture
  05 accepts "comparing".
- Security hardening: fixture 09's injected command is a harmless canary;
  `.gitignore` covers `.env*`, key files and `session-export*.jsonl`; the
  README says tool restraint is instruction-enforced and shows
  `hermes chat --toolsets skills -s goal-prompt-coach` for hard isolation,
  and notes that `goals.max_turns` persists; `/goal gate add` is suggested
  only for a plain local build or test command; other-runtime tool names are
  echoed only as plain product names; the test README warns about
  permissive approvals in a `--clone`d profile.

## 1.0.0 (2026-12-11, not released separately; first public release is 1.0.1)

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
