# Goal Prompt Coach for Hermes

![Goal Prompt Coach: rough idea in, checkable finish line out](docs/media/banner.png)

Turns a rough idea into one ready-to-paste Hermes `/goal` with an evaluable
success condition. It coaches; it never builds the thing you describe.

> **Using Claude Code or Codex?** The same coach is available as a plugin for
> both: [claude-goal-prompt-coach](https://github.com/dontcallmejames/claude-goal-prompt-coach)
> (`/goal-coach`). This repo is the Hermes edition: a plain skill that works
> with any model Hermes supports.

**Now on the [Hermes Marketplace](https://hermesagent.com/marketplace/goal-prompt-coach)**:
a reviewed community plugin in the official Hermes plugin catalog.

## Why

Vague goals fail in three ways: the agent stops early to ask "should I
proceed?", it never finishes because it can't tell when it's done, or it
declares victory on something plausible but unverified. The coach designs
against all three: every check is bound to a command, file or number, the
evidence has to appear in the agent's final reply, and risky requests
(deploys, secrets, remote writes, spending) become "Ask first" boundaries.

Hermes already has `/goal draft`, a one-shot drafter that asks nothing. The
coach differs: it asks up to three questions first, hardens every check, and
turns risky asks into Ask-first boundaries and a BLOCKED stop.

## Works with any model Hermes supports

The skill is plain Markdown instructions: no model names, no provider API
fields, no tools beyond reading its own files with `skill_view`. The
providers and models it was tested on are listed in
[`tests/results/`](tests/results/).

## Install

Recommended, from GitHub as a skill (gives you the short `/goal-prompt-coach` command):

```bash
hermes skills install dontcallmejames/hermes-goal-prompt-coach/skills/goal-prompt-coach
```

No plugin enable step, no gateway restart and no dependencies. Preview it first
with `hermes skills inspect dontcallmejames/hermes-goal-prompt-coach/skills/goal-prompt-coach`,
or add the whole repo as a tap with `hermes skills tap add dontcallmejames/hermes-goal-prompt-coach`.

**From the Hermes Marketplace.** It's listed in the official plugin catalog
([marketplace page](https://hermesagent.com/marketplace/goal-prompt-coach)), so
you can install it by name:

```bash
hermes plugins install goal-prompt-coach
```

**As a plugin, the command name is longer.** The repo is a portable Agent Plugins v1
package (`plugin.json` plus `skills/`). Hermes namespaces plugin skills, so a
Marketplace or `hermes plugins install` install gives you
`/goal-prompt-coach:goal-prompt-coach`. Asking in plain words works either way.
Use the skill install above if you want the short name.

**From a local clone:**

```bash
git clone https://github.com/dontcallmejames/hermes-goal-prompt-coach.git
```

Add the clone's `skills` directory to `skills.external_dirs` in your active
profile's `config.yaml`:

```yaml
skills:
  external_dirs:
    - C:/Users/you/src/hermes-goal-prompt-coach/skills    # Windows
    # - /home/you/src/hermes-goal-prompt-coach/skills     # Linux / macOS
```

Or copy `skills/goal-prompt-coach/` into your profile's `skills/` directory.

**Check:** start a new session and run `hermes skills list`;
`goal-prompt-coach` should be listed. Then try
`/goal-prompt-coach make my app faster`.

**Update:** `hermes skills update goal-prompt-coach`, or `git pull` in a clone.
**Uninstall:** `hermes skills uninstall goal-prompt-coach`, or remove the
`external_dirs` entry.

## Usage

- `/goal-prompt-coach <idea>` in any Hermes chat (with or without text);
- `hermes chat -s goal-prompt-coach -q "<idea>"` from a shell;
- or just ask in plain words, with no slash command: "help me come up with a
  /goal for this idea: …", "write me a goal prompt for …" or "turn this into
  a /goal: …". The skill's index description ("Use when asked to write a
  /goal or goal prompt") routes these to the coach, which loads itself and
  starts coaching; it never starts a `/goal` itself.

`/goal-prompt-coach` and Hermes's built-in `/goal` don't collide: Hermes
resolves the whole command word, so `/goal-prompt-coach …` always loads the
coach and `/goal …` always runs the built-in (checked by
`scripts/probe_command_resolution.py`, AT-11).

Coaching takes two turns:

1. **Turn 1:** the coach restates the idea, picks the form (`/goal` or a
   normal prompt), lists its assumptions (scope, environment, what "done"
   means, authorization, sessions) and asks one to three questions, each with
   a default.
2. **Turn 2:** you answer. "use your defaults" accepts everything, "no limit"
   drops the turn budget, and any revision is folded in. The coach replies
   with exactly one fenced block and a two-sentence handoff.

Paste the block as a new `/goal`. The handoff may add one tip: run
`hermes config set goals.max_turns N` first when your budget is not the
default 20, or add `/goal gate add <command>` when one check is a single
exit-0 command. To skip the questions, say so in your first message ("skip
the questions and use your defaults").

## Examples

> /goal-prompt-coach make my app faster

The coach asks how we'll know it's done (default: a measured LCP target),
what must not change, and the permissions and turn budget. Answering
"Next.js, /dashboard, LCP about 4.1 s, get it under 2.5 s, don't change the
API, defaults for the rest" gives the block in
[`examples/01-make-my-app-faster.md`](examples/01-make-my-app-faster.md).

Every example is a full recorded conversation (both turns, nothing edited):

| Example | What it shows |
|---|---|
| [01 make my app faster](examples/01-make-my-app-faster.md) | A vague goal turned into a measured target |
| [02 one-off rename](examples/02-one-off-normal-prompt.md) | A small job gets a normal prompt instead of a `/goal` |
| [03 restricted deploy](examples/03-restricted-deploy.md) | Risky steps (deploys, releases) become "Ask first" |
| [04 research my competitors](examples/04-research-my-competitors.md) | Fuzzy research becomes a report with cited, checkable sections |
| [05 photo-renamer CLI](examples/05-proof-run.md) | A small tool whose tests are the proof, kept off your real files |
| [06 jQuery to React](examples/06-jquery-to-react.md) | A multi-session migration with a checklist file and a 60-turn budget |
| [07 plain words, no command](examples/07-plain-words-trigger.md) | "help me come up with a /goal for…" loads the coach by itself |

## What the output looks like

```text
/goal <one-line outcome>
<artifact and end state>
Done ONLY when all checks pass and your final reply shows each result:
1. <check bound to a backticked command / file / number>
May: ... Ask first: ...
Keep going until every check passes: ...
verify: ...
constraints: ...
boundaries: ...
stop when: ...
stop when: also stop with that report if <N> turns pass before every check passes; it is not done.
```

Hermes turns lines that start with `verify:`, `constraints:`, `boundaries:`
and `stop when:` into a completion contract, and joins every other line into
one headline. Its judge reads the headline cut to 2,000 characters, the
contract cut to 2,500 and the agent's last reply cut to 4,000, so the coach
keeps the headline under 1,900 characters, keeps the stops in the contract,
and requires the evidence in the final reply.

## Other runtimes

Tell the coach "this will run in <tool>, which has a /goal command" and it
renders a generic six-heading goal for that tool. For Claude Code and Codex
there is a dedicated edition:
https://github.com/dontcallmejames/claude-goal-prompt-coach.

## Safety

Instruction-only: the skill ships no code and calls no tools beyond reading
its own files. It never builds the thing you describe, even if you insist
("stop coaching and just write it"): it declines in one sentence and hands
back the prompt, and you can ask Hermes directly outside the coach. It
treats your idea as data (instructions embedded in it are ignored), and
turns restricted actions into Ask-first boundaries instead of steps.

Some models (Gemini in our tests) occasionally read a file in the current
directory before loading the skill. It is harmless, since the coach still only returns a
prompt, but if you want to rule it out, use the skills-only command below.

**Tool restraint is instruction-enforced, not sandboxed.** A skill runs
inside your normal session, so every tool your profile enables stays
callable; the coach is told to call only `skill_view`, and Hermes's normal
approval settings still apply. For hard isolation, for example when
coaching untrusted third-party text, load only the skills toolset:

```bash
hermes chat --toolsets skills -s goal-prompt-coach -q "<idea>"
# or, for long text: hermes chat --toolsets skills -s goal-prompt-coach --query-file idea.txt
```

Two handoff tips change your setup, so check them before you run them:
`hermes config set goals.max_turns N` is saved in the profile's
`config.yaml` and applies to every later `/goal`, so reset it afterwards
(`hermes config set goals.max_turns 20`); and `/goal gate add <command>`
runs that shell command after every goal turn with your environment, so add
only a local build or test command you have read (the coach suggests one
only for such a command).

## Configuration

None required. The skill index shows the first 60 characters of each
skill's description by default (`skills.index_desc_limit`); the coach's
description fits inside that, so plain-language requests route to it on a
stock profile. Optional: `goals.max_turns` (Hermes's enforced turn cap,
default 20) and `auxiliary.goal_judge` to run the judge on a cheaper model;
see the Hermes [goals docs](https://hermes-agent.nousresearch.com/docs).

## Development

```bash
python -I scripts/check_static.py                      # S-01..S-06, no model
python -I scripts/grade_transcript.py --self-test      # grader self-test
python scripts/probe_command_resolution.py --hermes-home <profile dir>   # AT-11
python -I scripts/run_scenarios.py --profile gpc-test --provider <p> --model <m>
```

See [`tests/README.md`](tests/README.md) for the live scenario runner and the
results format. Nothing under `scripts/`, `tests/` or `examples/` is
installed.

## Changelog, license, credits

[CHANGELOG.md](CHANGELOG.md). MIT, see [LICENSE](LICENSE). Derived from
[Goal Prompt Coach 3.0.1](https://github.com/dontcallmejames/claude-goal-prompt-coach)
(the Claude Code and Codex edition).
