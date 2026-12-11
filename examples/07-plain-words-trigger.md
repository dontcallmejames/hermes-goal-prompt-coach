# Example: asking in plain words, no slash command

You don't have to remember the command. Asking for a goal in plain words loads the coach on its own (its first and only tool calls are reading its own files), and it starts coaching instead of starting a `/goal`.

Captured live on Hermes Agent 2026.9.24 with Claude Opus 5.5; only line endings were normalized.

## User

```text
help me come up with a /goal for this idea: add a dark mode toggle to my React app that remembers the user's choice
```

## Coach, Turn 1

> **Idea:** Add a toggle to your React app that switches between light and dark themes and remembers the user's choice, so it's still applied after a reload or a later visit.
> **Form:** `/goal` prompt, because the work covers several files (toggle component, theme styles, persistence, tests) and needs a real "it survives a reload" check before it can stop.
>
> **Assumptions (correct any):**
> - Scope: in scope are a toggle control, light and dark theme styles for the existing UI, and saving the choice in the browser (localStorage). Out of scope are syncing the choice to a user account or backend, and redesigning the existing colours.
> - Environment: an existing React app with a `package.json` that defines `test` and `build` scripts, running locally in a browser. The styling approach (CSS variables, Tailwind, CSS-in-JS) stays whatever the app already uses.
> - Done means: clicking the toggle switches the theme, the choice is still applied after a full page reload, and the existing build and tests still pass.
> - Permissions: it can inspect the repo, make in-scope, reversible local changes, and run builds, tests and a local dev server. It asks first before adding new dependencies, making external writes, or doing anything destructive.
> - Sessions: one session.
>
> **Questions (reply "use your defaults" to accept all):**
> 1. How will we know it's done? What should prove the toggle works and the choice is remembered? Default: `npm test` exits 0, including a new test file showing that the toggle flips the theme and that a saved choice is restored on mount; and in a real local browser, after choosing dark and reloading, the page is still dark, saved as `dark-after-reload.png` along with the computed background colour.
> 2. What should a first-time visitor see, and are there limits on how it's built? Default: first visit follows the OS `prefers-color-scheme` setting, the saved choice overrides it after that, no new dependencies, and no flash of the wrong theme on reload isn't a hard requirement.
> 3. What may it do without asking, and how many turns before it stops and reports? Default: in-scope, reversible local changes only; stop after 20 turns. Say 'no limit' to run until done or blocked.

## User

```text
Vite + React 18 with plain CSS. Follow the system setting until the user picks, then remember it in localStorage. Proof: the existing Vitest suite passes plus a new test for the toggle. Defaults for the rest.
```

## Coach, Turn 2

> I used your answers and the defaults for everything else: in-scope, reversible local changes, and a 20-turn budget.

```text
/goal Add a dark mode toggle to the Vite + React 18 app that follows the system theme until chosen, then remembers it.
A `ThemeToggle` component and plain-CSS dark theme live in `src/`. The user's choice persists in `localStorage`; without one, the OS `prefers-color-scheme` setting applies.
Done ONLY when all checks pass and your final reply shows each result:
1. The `test` script in `package.json` (Vitest) exits 0 with 0 failed tests; show the summary line.
2. `npx vitest run src/ThemeToggle.test.jsx` passes a test: no saved choice plus mocked `prefers-color-scheme: dark` gives dark; light gives light.
3. `npx vitest run src/ThemeToggle.test.jsx` passes a test: clicking the toggle flips the theme on `<html>` and saves it to `localStorage`.
4. `npx vitest run src/ThemeToggle.test.jsx` passes a test: a saved `localStorage` choice overrides the opposite system setting on mount.
5. `npm run build` exits 0; show its final output line.
May: inspect local context; make in-scope, reversible changes; run checks. Ask first: external writes, destructive/irreversible actions, purchases/cost, material scope change.
Keep going until every check passes: diagnose and work through ordinary errors, timeouts and failing tools; don't end a turn with only a plan, a list of next steps, or an offer to continue.
verify: every numbered check above passes, and the final reply shows each check's command or file and its output; a check that never ran is not evidence; flag anything unverified.
constraints: Ask before adding any dependency, including theme libraries, CSS frameworks or test utilities; Ask before deleting or weakening existing tests; Ask before changing existing light-theme colours.
boundaries: `src/`, global CSS files, `index.html`, Vitest setup files; use `.tsx` file names if the app is TypeScript; local Vite and Vitest commands only.
stop when: an authorization boundary, a real scope change, or input only the user can give is reached; report the obstacle, what you tried and the results, the unmet checks, and the smallest decision needed. A turn limit is not done.
stop when: also stop with that report if 20 turns pass before every check passes; it is not done.
```

> Paste this as a new `/goal` in Hermes; then add `/goal gate add npm test` so done requires it to pass. It will most likely stop BLOCKED if the Vitest setup has no DOM environment or Testing Library and adding one needs a new dev dependency.
