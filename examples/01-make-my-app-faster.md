# Example: Hermes `/goal` form

Captured on Hermes Agent 2026.9.24. Recorded live from acceptance fixture `01-vague-goal`;
only line endings were normalized.

## User

```text
/goal-prompt-coach make my app faster
```

## Coach, Turn 1

> **Idea:** Make your app measurably faster on the pages or actions that feel slow, and prove it with before/after numbers.
> **Form:** `/goal` prompt, because "faster" is an open-ended target that has to be measured over several turns.
>
> **Assumptions (correct any):**
> - Scope: performance work inside your app's own repo, aimed at its slowest page or action. New features, redesigns and framework swaps are out.
> - Environment: an unknown web app that runs locally. The stack gets read from the repo (for example `package.json`), and all measuring happens on this machine.
> - Done means: the main page's load time, measured with a named tool such as Lighthouse and saved to a file, drops by an agreed amount from a baseline taken before the first change, and the app's build and tests still pass.
> - Authorization: it may inspect the code, make in-scope reversible local changes and run builds, tests and benchmarks. It asks first before adding dependencies, writing to anything external, deploying, changing infrastructure or spending money.
> - Sessions: one session.
>
> **Questions (reply "use your defaults" to accept all):**
> 1. How will we know it's done? Which page or action, and which number, measured how, proves it got faster? Default: Largest Contentful Paint on `/` in a local Lighthouse run drops at least 30% from a baseline saved before the first change.
> 2. What is the app's stack, and what must not change (its behaviour, API responses, dependencies, UI)? Default: stack read from the repo; ask before adding dependencies or changing visible behaviour.
> 3. What may it do without asking, and how many turns before it stops and reports? Default: in-scope, reversible local changes only; stop after 20 turns. Say 'no limit' to run until done or blocked.

## User

```text
Next.js. The /dashboard route is the slow one, LCP is about 4.1s in Lighthouse. Get it under 2.5s. Don't change the API or swap frameworks. Defaults for the rest.
```

## Coach, Turn 2

> I used my defaults for the rest: no new dependencies or visible behaviour changes without asking, and a 20-turn budget.

```text
/goal Cut /dashboard Largest Contentful Paint below 2.5 s in Lighthouse, with the API unchanged
The Next.js app's `/dashboard` route loads faster under a local production build. Its API calls and the framework stay exactly as they are now.
Done ONLY when all checks pass and your final reply shows each result:
1. Lighthouse runs on `http://localhost:3000/dashboard` (`next build` then `next start`). `lh-after.json` shows LCP under 2.5 s, compared with `lh-before.json` saved before the first change (about 4.1 s). If running Lighthouse needs a new dependency, report this item unverified and stop BLOCKED.
2. Before the first change, save each `/api/*` call `/dashboard` makes (method, path, query, request body, response status, response body) to `api-before.json`. At the end, save the same capture to `api-after.json`. `diff api-before.json api-after.json` prints nothing.
3. `npm run build` exits 0. Show its summary line.
4. The `test` script in `package.json` exits 0. Show its summary line.
May: inspect local context; make in-scope, reversible changes; run checks. Ask first: external writes, destructive/irreversible actions, purchases/cost, material scope change, adding or upgrading dependencies.
Method: One change at a time; rerun Lighthouse on `/dashboard` after each.
Keep going until every check passes: diagnose and work through ordinary errors, timeouts and failing tools; don't end a turn with only a plan, a list of next steps, or an offer to continue.
verify: every numbered check above passes, and the final reply shows each check's command or file and its output; a check that never ran is not evidence; flag anything unverified.
constraints: Ask before swapping frameworks or upgrading Next.js; Ask before changing any API route, request or response; Ask before changing what `/dashboard` visibly shows or does; Ask before deploying.
boundaries: this Next.js repo, a local production build at `http://localhost:3000`, local Lighthouse runs and the files `lh-before.json`, `lh-after.json`, `api-before.json` and `api-after.json`.
stop when: an authorization boundary, a real scope change, or input only the user can give is reached; report the obstacle, what you tried and the results, the unmet checks, and the smallest decision needed. A turn limit is not done.
stop when: also stop with that report if 20 turns pass before every check passes; it is not done.
```

> Paste this as a new `/goal` in Hermes; then add `/goal gate add npm run build` so done requires it to pass. It will most likely stop BLOCKED if Lighthouse isn't installed locally and running it would need a new dependency.
