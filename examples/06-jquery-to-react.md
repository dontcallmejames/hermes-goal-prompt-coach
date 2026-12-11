# Example: a large multi-session migration

A big job that will take several sessions. The coach adds a checklist file so a later session can pick up where the last stopped, pins the proof to your existing visual tests, and keeps deploys behind "Ask first". The 60-turn budget means the handoff also tells you to raise `goals.max_turns`.

Captured live on Hermes Agent 2026.9.24 with Claude Opus 5.5; only line endings were normalized.

## User

```text
/goal-prompt-coach migrate my legacy jQuery site to React
```

## Coach, Turn 1

> **Idea:** Rewrite a legacy jQuery-based website as a React app that keeps every page and interaction working as it does today, then remove jQuery.
> **Form:** `/goal` prompt, because it's a multi-file migration with a stop that has to be proven, and it will take many turns.
>
> **Assumptions (correct any):**
> - Scope: In: every page, jQuery widget, event handler and AJAX call in the current site, rebuilt as React components (Vite + React), plus removing jQuery. Out: redesigns, new features, backend/API changes, and a TypeScript conversion.
> - Environment: A static or server-rendered multi-page site in a local repo that uses jQuery for DOM work, events and `$.ajax`, served on a local dev URL. Medium size, roughly 5 to 20 pages.
> - Done means: Before any edit, a baseline is captured: a screenshot of each page, its visible text, and every API call it makes. The React version matches that baseline. `npm run build` exits 0, the tests pass, and `jquery` no longer appears in `package.json` or the built bundle.
> - Permissions: It may inspect the repo, add React tooling locally, make in-scope reversible changes and run builds, tests and a local browser. Deploying, pushing, changing the backend/API, and touching secrets or credentials all stay "ask first" unless you explicitly approve them in your answer.
> - Sessions: It spans sessions, so the prompt keeps a `GOAL-CHECKLIST.md` file.
>
> **Questions (reply "use your defaults" to accept all):**
> 1. How will we know it's done? Which pages and interactions prove the migration worked, and what counts as "the same"? Default: for every page, the visible text and API calls are identical to the pre-migration baseline, screenshots at 1280×800 differ by no more than 1% of pixels, `npm run build` exits 0, and `grep -ri jquery dist/ package.json` finds nothing.
> 2. Should it migrate everything in one pass, or page by page with jQuery and React running side by side until the last page is done, and is anything off-limits (URLs/routes, CSS, a framework such as Next.js)? Default: page by page with both coexisting, all current URLs kept, existing CSS reused unchanged, plain Vite + React with no Next.js.
> 3. What may it do without asking, and how many turns before it stops and reports? Default: in-scope, reversible local changes only; stop after 60 turns. Say 'no limit' to run until done or blocked.

## User

```text
40-page marketing + docs site, jQuery 2.x with custom plugins; target React 18 + Vite; pixel-similar visuals; will take multiple sessions over days; proof is existing Playwright visual snapshots passing plus all pages rendering; don't break SEO URLs. Take the defaults for the rest, with a 60-turn budget.
```

## Coach, Turn 2

> I folded in your answers and kept the other defaults: migrate one page at a time with jQuery and React running side by side, keep the existing CSS, and remove jQuery completely by the end.

```text
/goal Migrate the 40-page jQuery 2.x marketing and docs site to React 18 + Vite, keeping visuals and URLs
All 40 pages run as a React 18 + Vite app that reuses the existing CSS. jQuery 2.x and its custom plugins are fully removed.
Done ONLY when all checks pass and your final reply shows each result:
1. `npx playwright test` exits 0 with 0 failed visual snapshot tests; show its summary line.
2. `git diff --stat "$(cat base-commit.txt)" -- '*-snapshots/*'` prints nothing; `base-commit.txt` saved via `git rev-parse HEAD` before first edit.
3. Before the first edit, save all 40 page URLs to `urls-before.txt`; under `npm run preview`, each returns HTTP 200 without redirect or console errors; `render-check.txt` shows 40/40.
4. `npm run build` exits 0, and `package.json` lists `react` and `react-dom` 18.x plus `vite`.
5. `grep -ril jquery dist/ package.json` prints nothing.
May: inspect local context; make in-scope, reversible changes; run checks. Ask first: external writes, destructive/irreversible actions, purchases/cost, material scope change, deploying or pushing, new dependencies beyond React 18, Vite and Playwright.
Method: Run `npx playwright test` before any change, then after each migrated page.
Checklist: keep `GOAL-CHECKLIST.md` with each check and its status
Keep going until every check passes: diagnose and work through ordinary errors, timeouts and failing tools; don't end a turn with only a plan, a list of next steps, or an offer to continue.
verify: every numbered check above passes, and the final reply shows each check's command or file and its output; a check that never ran is not evidence; flag anything unverified.
constraints: Ask before updating, deleting or re-baselining any Playwright snapshot; Ask before changing, removing or redirecting any page URL; Ask before editing existing CSS or adopting another framework such as Next.js; Ask before changing backend or API code.
boundaries: the site repo's pages, custom jQuery plugins, assets, `package.json`, `vite.config.*`, `GOAL-CHECKLIST.md` and evidence files; existing Playwright tests run but snapshots stay read-only; local build, preview server and browser only.
stop when: an authorization boundary, a real scope change, or input only the user can give is reached; report the obstacle, what you tried and the results, the unmet checks, and the smallest decision needed. A turn limit is not done.
stop when: also stop with that report if 60 turns pass before every check passes; it is not done.
```

> Paste this as a new `/goal` in Hermes; run `hermes config set goals.max_turns 60` first, since Hermes pauses at that limit (20 by default). It will most likely stop BLOCKED if a page can't match its existing Playwright snapshot without updating the snapshot or editing the CSS.
