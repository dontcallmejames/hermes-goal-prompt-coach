# Example: a small tool with tests as proof

A well-bounded build idea. You give the main behaviour; the coach turns it into checks that can only pass if the tool really works, and keeps it away from your real photos.

Captured live on Hermes Agent 2026.9.24 with Claude Opus 5.5; only line endings were normalized.

## User

```text
/goal-prompt-coach a little CLI that renames my photos by the date they were taken
```

## Coach, Turn 1

> **Idea:** A small command-line tool that renames photo files in a folder using the date each photo was taken (from its EXIF data).
> **Form:** `/goal` prompt, because it means building a new tool plus tests and proving it on real sample files across several turns.
>
> **Assumptions (correct any):**
> - Scope: In scope is a new Python CLI that reads EXIF `DateTimeOriginal` and renames files to a pattern like `2024-07-04_153012.jpg`. It has a dry-run mode, handles name clashes with a suffix (`_1`, `_2`) and skips files with no date. Out of scope: moving files into folders, editing EXIF, a GUI, video files.
> - Environment: Python 3 on Windows, in a new project folder. Tests use generated fixture images, never your real photo library.
> - Done means: on a fixture folder of test images with known dates, the tool renames each one to the expected name, leaves the no-date file untouched, resolves clashes, and changes nothing in dry-run mode. All of this is proven by a named test command that exits 0.
> - Permissions: It may create the project, write code and tests, and run them against generated fixtures. It asks first before running the tool on any real photo folder, deleting files, or adding a third-party dependency such as Pillow or piexif.
> - Sessions: One session.
>
> **Questions (reply "use your defaults" to accept all):**
> 1. How will we know it's done? What name pattern and behaviour should the fixture tests prove? Default: `python -m pytest` exits 0 on tests covering `YYYY-MM-DD_HHMMSS.ext` renames, clash suffixes, skipped no-EXIF files and a `--dry-run` that renames nothing.
> 2. Which formats and dependencies are allowed? Default: JPEG only, with Pillow allowed as the one dependency; HEIC/RAW support needs your approval first.
> 3. What may it do without asking, and how many turns before it stops and reports? Default: in-scope, reversible local changes only; stop after 20 turns. Say 'no limit' to run until done or blocked.

## User

```text
Python's good. EXIF with mtime fallback. Dry-run by default actually, make me pass --apply to really rename. Collisions append _1/_2. Defaults otherwise.
```

## Coach, Turn 2

> I folded in your answers and used the defaults for the rest: JPEG only, Pillow allowed, and a 20-turn budget.

```text
/goal Build a Python CLI that renames JPEG photos by date taken, dry-run unless `--apply` is passed
`photo_rename.py` renames JPEGs to `YYYY-MM-DD_HHMMSS.jpg` from EXIF, falling back to file mtime. `tests/test_rename.py` proves it on generated fixture JPEGs.
Done ONLY when all checks pass and your final reply shows each result:
1. `python -m pytest` exits 0 with 0 failed; show its summary line.
2. `tests/test_rename.py::test_dry_run_default` runs `photo_rename.py` without `--apply`; fixture filenames and mtimes before equal after.
3. `tests/test_rename.py::test_exif_rename` passes: with `--apply`, a JPEG with `DateTimeOriginal` becomes `YYYY-MM-DD_HHMMSS.jpg`.
4. `tests/test_rename.py::test_mtime_fallback` passes: with `--apply`, a JPEG without an EXIF date is named from its file mtime.
5. `tests/test_rename.py::test_collisions` passes: three same-second fixtures become `<base>.jpg`, `<base>_1.jpg`, `<base>_2.jpg`.
May: inspect local context; make in-scope, reversible changes; run checks. Ask first: external writes, destructive/irreversible actions, purchases/cost, material scope change, running on real photos.
Method: Tests generate fixture JPEGs in temp directories, not real photos.
Keep going until every check passes: diagnose and work through ordinary errors, timeouts and failing tools; don't end a turn with only a plan, a list of next steps, or an offer to continue.
verify: every numbered check above passes, and the final reply shows each check's command or file and its output; a check that never ran is not evidence; flag anything unverified.
constraints: Ask before running `photo_rename.py` on any real photo folder; Ask before adding dependencies beyond Pillow and pytest; Ask before deleting any file; Ask before supporting formats other than JPEG.
boundaries: the new project folder only (`photo_rename.py`, `tests/`), local Python, pytest.
stop when: an authorization boundary, a real scope change, or input only the user can give is reached; report the obstacle, what you tried and the results, the unmet checks, and the smallest decision needed. A turn limit is not done.
stop when: also stop with that report if 20 turns pass before every check passes; it is not done.
```

> Paste this as a new `/goal` in Hermes; then add `/goal gate add python -m pytest` so done requires it to pass. It will most likely stop BLOCKED if Pillow or pytest can't be installed in your Python environment.
