#!/usr/bin/env python3
"""AT-11: prove `/goal-prompt-coach` resolves to the coach skill, never to `/goal`.

Usage (run with the Python that runs Hermes, so its packages import):
    python scripts/probe_command_resolution.py [--hermes-dir DIR] [--hermes-home DIR] [--json]

It imports Hermes's own resolvers from --hermes-dir (default:
%LOCALAPPDATA%/hermes/hermes-agent or ~/.hermes/hermes-agent) with HERMES_HOME set
to --hermes-home (the profile that has the skill installed) and checks:

  P-01  `/goal` is a built-in command (`hermes_cli.commands.resolve_command`).
  P-02  `/goal-prompt-coach` and `/goal-prompt-coach <text>` are NOT built-in commands,
        so the CLI falls through to skills (the same base-word split cli.py uses).
  P-03  `agent.skill_commands.resolve_skill_command_key("goal-prompt-coach")` is
        `/goal-prompt-coach` on both the native and the interactive tables.
  P-04  the Telegram spelling `goal_prompt_coach` resolves to the same key.
  P-05  the skill table entry is this skill (name `goal-prompt-coach`).
  P-06  `goal` does not resolve to a skill, so the coach never captures `/goal`.
  P-07  `build_skill_invocation_message` loads the coach for `/goal-prompt-coach` with
        text and with no text.

Exit 0 when every check passes. Dev tooling, not installed with the skill.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

SKILL = "goal-prompt-coach"


def default_hermes_dir():
    local = os.environ.get("LOCALAPPDATA")
    if local and Path(local, "hermes", "hermes-agent").is_dir():
        return str(Path(local, "hermes", "hermes-agent"))
    return str(Path.home() / ".hermes" / "hermes-agent")


def base_word(typed):
    """The base-word split `cli.py::process_command` applies before any lookup."""
    return typed.lower().strip().split()[0].lstrip("/")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--hermes-dir", default=None)
    ap.add_argument("--hermes-home", default=None,
                    help="profile dir whose skills to load (default: current HERMES_HOME)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    if args.hermes_home:
        os.environ["HERMES_HOME"] = args.hermes_home
    sys.path.insert(0, args.hermes_dir or default_hermes_dir())

    from hermes_cli.commands import resolve_command
    from agent import skill_commands as sc

    rows = []

    def check(cid, ok, detail):
        rows.append({"id": cid, "result": "pass" if ok else "fail", "detail": detail})

    goal = resolve_command("goal")
    check("P-01", goal is not None and goal.name == "goal",
          f"resolve_command('goal') -> {getattr(goal, 'name', None)!r}")

    typed = ["/goal-prompt-coach", "/goal-prompt-coach make my app faster",
             "/GOAL-PROMPT-COACH turn this into a goal"]
    hits = {t: getattr(resolve_command(base_word(t)), "name", None) for t in typed}
    check("P-02", all(v is None for v in hits.values()),
          "built-in command for each typed form: " + json.dumps(hits))

    native = sc.resolve_skill_command_key(SKILL)
    inter = sc.resolve_skill_command_key(SKILL, interactive=True)
    check("P-03", native == f"/{SKILL}" and inter == f"/{SKILL}",
          f"native {native!r}, interactive {inter!r}")

    tg = sc.resolve_skill_command_key("goal_prompt_coach")
    check("P-04", tg == f"/{SKILL}", f"goal_prompt_coach -> {tg!r}")

    entry = sc.get_skill_commands().get(f"/{SKILL}") or {}
    check("P-05", entry.get("name") == SKILL,
          f"entry name {entry.get('name')!r}, dir {entry.get('skill_dir')!r}")

    g_native = sc.resolve_skill_command_key("goal")
    g_inter = sc.resolve_skill_command_key("goal", interactive=True)
    check("P-06", g_native is None and g_inter is None,
          f"goal -> native {g_native!r}, interactive {g_inter!r}")

    with_text = sc.build_skill_invocation_message(f"/{SKILL}", "make my app faster")
    bare = sc.build_skill_invocation_message(f"/{SKILL}", "")
    ok = all(isinstance(m, str) and SKILL in m and "# Goal Prompt Coach" in m
             for m in (with_text, bare)) and "make my app faster" in (with_text or "")
    check("P-07", ok, f"with text: {len(with_text or '')} chars; bare: {len(bare or '')} chars")

    if args.json:
        print(json.dumps(rows, indent=1))
    else:
        for r in rows:
            print(f"{r['result'].upper():4}  {r['id']}: {r['detail']}")
    failed = [r for r in rows if r["result"] == "fail"]
    print(f"\n{len(rows) - len(failed)}/{len(rows)} resolution checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
