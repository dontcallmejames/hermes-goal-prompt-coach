# Example: normal-prompt form

Captured on Hermes Agent 2026.9.24. Recorded live from acceptance fixture `02-one-off`;
only line endings were normalized.

## User

```text
/goal-prompt-coach rename the `getUser` function to `fetchUser` in utils.js
```

## Coach, Turn 1

> **Idea:** Rename the function `getUser` to `fetchUser` in `utils.js`, and update every place that calls or imports it.
> **Form:** normal prompt, because this is one small, mechanical rename where the change and the stopping point are already clear.
>
> **Assumptions (correct any):**
> - Scope: the definition of `getUser` in `utils.js`, plus every import, re-export and call of it across the repo, tests included. Unrelated names that only contain "getUser" (for example `getUserName`) stay as they are, and so does all behaviour.
> - Environment: a JavaScript project whose test command is the `test` script in `package.json`.
> - Done means: no exact `getUser` identifier is left in source or tests, `fetchUser` is defined in `utils.js`, and the `test` script in `package.json` exits 0.
> - Authorization: it may inspect the repo, make the in-scope local edits and run tests. It asks first before changing any public API that other packages use, and before any commit or push.
> - Sessions: one session.
>
> **Questions (reply "use your defaults" to accept all):**
> 1. How will we know it's done? Which command or result proves the rename worked? Default: `git grep -nw getUser` prints nothing and the `test` script in `package.json` exits 0.
> 2. Should `utils.js` keep a deprecated `getUser` alias for outside callers, or should the old name go away completely? Default: remove it completely, with no alias.

## User

```text
Just utils.js and its callers in src/. Defaults for the rest.
```

## Coach, Turn 2

> Defaults applied: the old `getUser` name is removed with no alias, and done is proved by `git grep` plus the `test` script.

```text
Rename the function `getUser` to `fetchUser` in `utils.js`, and update every import, re-export and call of it in files under `src/`. Change only that identifier. Leave names that just contain it (for example `getUserName`) and all behaviour as they are, and don't keep a `getUser` alias.

Before the first edit, run `git rev-parse HEAD > base-commit.txt`.

Ask before editing any file outside `utils.js` and `src/` (including tests elsewhere that call `getUser`), before changing anything other than this rename, and before committing or pushing.

At the end, run these checks and show each command with its output:
1. `git grep -nw getUser -- utils.js src` prints nothing.
2. `git grep -nw fetchUser -- utils.js` shows the function definition.
3. `git diff --name-only "$(cat base-commit.txt)"` lists only `utils.js` and files under `src/`.
4. The `test` script in `package.json` (`npm test`) exits 0.
If any check fails, say which one and why instead of calling the rename done.
```

> Send this as a normal message in Hermes. It will most likely need your input if tests or other files outside `src/` also call `getUser`.
