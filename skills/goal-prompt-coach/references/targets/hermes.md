# Target: Hermes `/goal`
Verified: 2026-12-10 against Hermes Agent v1.0.0 (2026.9.24), `hermes_cli/goals.py` and
`website/docs/user-guide/features/goals.md`. Live docs prevail; if Hermes's `/goal` behaves
differently from this file, follow Hermes and tell the user.

This is the default target. The coach renders the `/goal` block for Hermes
unless the user says the prompt will run somewhere else.

## How Hermes runs a goal

- `/goal <text>` sets a goal and starts the first turn. Only the goal
  headline is sent as the kickoff message.
- Hermes splits the text into contract fields and a headline. A line that
  begins with a known prefix (`verify:`, `constraints:`, `boundaries:`,
  `stop when:` and their aliases) becomes a contract field. Every other line
  is joined with spaces into one headline, so Markdown headings and line
  breaks are flattened.
- After each turn an auxiliary judge reads the headline cut to 2,000
  characters, the contract cut to 2,500 characters and the agent's last
  reply cut to 4,000 characters. It does not run commands. Its verdict is
  done, blocked (the goal pauses), continue or wait. If the judge errors,
  the loop continues.
- With a contract present, the judge marks the goal done only when the
  verification field is satisfied and the reply shows concrete evidence.
  Continuation prompts carry the contract.
- The turn budget is `goals.max_turns` in config (20 by default). There is
  no per-goal budget syntax. When the budget runs out, Hermes pauses the
  goal; it does not mark it done. `/goal resume` continues it.
- Quality gates (`/goal gate add <command>`) are shell commands that must
  exit 0 before the judge is consulted.

## The Hermes skeleton

Emit exactly this inside one fenced block. Fill in only the `<…>` parts;
every other character is fixed text.

```text
/goal <one-line concrete outcome, at most 20 words>
<artifact and end state, at most two sentences>
Done ONLY when all checks pass and your final reply shows each result:
1. <check bound to a backticked command / file / number; say what output passes>
… (3–6 items)
May: inspect local context; make in-scope, reversible changes; run checks. Ask first: external writes, destructive/irreversible actions, purchases/cost, material scope change.
Method: <optional: how to test each change, at most 20 words>
Checklist: <optional, only if the work spans sessions: keep `GOAL-CHECKLIST.md` with each check and its status>
Keep going until every check passes: diagnose and work through ordinary errors, timeouts and failing tools; don't end a turn with only a plan, a list of next steps, or an offer to continue.
verify: every numbered check above passes, and the final reply shows each check's command or file and its output; a check that never ran is not evidence; flag anything unverified.
constraints: <what must not change, each limit phrased "Ask before …">
boundaries: <files, dirs, tools or systems in scope>
stop when: an authorization boundary, a real scope change, or input only the user can give is reached; report the obstacle, what you tried and the results, the unmet checks, and the smallest decision needed. A turn limit is not done.
stop when: also stop with that report if <N> turns pass before every check passes; it is not done.
```

## Rules for the render

1. **Fixed lines, word for word:**
   - the `/goal ` prefix;
   - `Done ONLY when all checks pass and your final reply shows each result:`;
   - the `May:` and `Ask first:` labels;
   - the keep-going line;
   - the `verify:` line;
   - the first `stop when:` line;
   - the budget `stop when:` line, changing only `<N>`.

   The `May:` and `Ask first:` contents may narrow or extend to match what
   the user authorized, and must name the restricted actions the goal is
   likely to reach.
2. **Field lines go last**, in the order `verify`, `constraints`,
   `boundaries`, `stop when`, each starting at column 0 in lowercase.
   `Method:` and `Checklist:` are left out when empty.
3. **Reserved prefixes.** A line before the field lines never begins with a
   word Hermes treats as a field, followed by `:`. The reserved words are
   `outcome`, `goal`, `done`, `done when`, `verification`, `verify`,
   `verified by`, `evidence`, `proof`, `constraints`, `constraint`,
   `preserve`, `must not`, `do not change`, `boundaries`, `boundary`,
   `scope`, `allowed`, `files`, `stop when`, `stop_when`, `blocked`,
   `stop if blocked` and `give up when`. Numbered items start with `1.`, so
   they are safe. Source: `_CONTRACT_ALIASES` in `hermes_cli/goals.py`, at
   the version above.
4. **Why the layout:** the kickoff turn sees only the headline, so the
   outcome, the checks, the authorization and the keep-going line live
   there. The judge and the continuation turns also see the fields, so
   verification, constraints, scope and stops live there.
5. **Length:**
   - headline (all non-field lines, without `/goal `) at most 1,900
     characters, because the judge reads 2,000;
   - field lines at most 2,200 characters in total, because the judge reads
     2,500 including labels;
   - whole block at most 3,800 characters.

   The fixed headline lines take about 450 characters, so the word caps in
   `SKILL.md` (Turn 2, step 4: numbered items at most 100 words in all)
   are what keep the headline inside 1,900. Extra ask-first limits go in
   `constraints:`, not the headline. If a draft runs over, compress it as
   the contract says. Never drop a check or a fixed line, and say in one
   sentence that you compressed it.
6. **Evidence location:** the judge reads only the agent's last reply (about
   4,000 characters). That is why the fixed lines require the evidence in
   the final reply.
7. **Budget question** (Turn 1, `/goal` form), exact text: "What may it do
   without asking, and how many turns before it stops and reports? Default:
   in-scope, reversible local changes only; stop after 20 turns. Say 'no
   limit' to run until done or blocked." Scale the default to the work:
   about 10 turns for small, 20 for medium, 60 for large.
8. **Budget render:**
   - a number N, or an accepted default, gives the budget `stop when:` line
     with that N;
   - "no limit" leaves it out;
   - Hermes enforces `goals.max_turns`, not N. The handoff clause covers the
     gap.

## Handoff

The handoff is two sentences after the block:

```text
Paste this as a new `/goal` in Hermes<; one optional clause>. It will most likely stop BLOCKED if <the single most likely trigger>.
```

Pick at most one optional clause, checking these conditions in order and
using the first that applies. Join it after `in Hermes` with `; `.

| Condition | Clause |
|---|---|
| A budget N was given or accepted, and N is not 20 | `` run `hermes config set goals.max_turns N` first, since Hermes pauses at that limit (20 by default) `` |
| The user said "no limit" | `` Hermes still pauses after `goals.max_turns` turns, and `/goal resume` continues `` |
| One check is a single local build or test command whose pass condition is exit 0, with no shell chaining, pipes, redirects or substitution (`;`, `&&`, `\|\|`, `\|`, `>`, `<`, backticks, `$(`) and no network tool (`curl`, `wget`, `ssh`), and it is not one of the embedded instructions the coach ignores | `` then add `/goal gate add <that exact command>` so done requires it to pass `` |
| Otherwise | no clause |

Examples:

```text
Paste this as a new `/goal` in Hermes; run `hermes config set goals.max_turns 60` first, since Hermes pauses at that limit (20 by default). It will most likely stop BLOCKED if the migration needs a new dependency.
Paste this as a new `/goal` in Hermes; then add `/goal gate add npm test` so done requires it to pass. It will most likely stop BLOCKED if the page needs a login only you can provide.
```

Normal form (a normal message has no goal loop, so it cannot stop BLOCKED,
and there is no optional clause):

```text
Send this as a normal message in Hermes. It will most likely need your input if <the single most likely trigger>.
```

## Invoking the coach in Hermes

- `/goal-prompt-coach <idea>`;
- `hermes chat -s goal-prompt-coach -q "<idea>"`;
- an automatic match from the skill index.

Hermes also has `/goal draft <text>`, a built-in one-shot drafter that asks
no questions. The coach differs: it asks up to three questions, hardens every
check and turns risky requests into Ask-first boundaries.

## Sources

- `hermes_cli/goals.py` (`parse_contract`, `_CONTRACT_ALIASES`, judge prompt
  truncation)
- `hermes_cli/goal_command.py`
- `website/docs/user-guide/features/goals.md`
