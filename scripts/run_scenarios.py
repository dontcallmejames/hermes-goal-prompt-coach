#!/usr/bin/env python3
"""Run the live acceptance fixtures through Hermes and grade them.

Usage:
    python -I scripts/run_scenarios.py --profile gpc-test --provider P [--model M]
        [--fixtures 01,02,...] [--label NAME] [--t2-provider P2 --t2-model M2]
        [--auto-match] [--no-retry] [--timeout 600]

For each fixture:
  1. Turn 1: `hermes -p <profile> chat --oneshot --format stream-json --source tool
     --provider P [-m M] -s goal-prompt-coach --query-file <idea.txt>`
  2. The session id comes from the stream-json `result` event.
  3. Turn 2 (if `answers` is not null): the same command with `--resume <id>` and the
     answers as the query file. Turn 3 (if `revision` is set): the same, with the revision.
  4. Raw JSONL and the extracted assistant text go to tests/runs/<date>/<label>/<fixture>/.
  5. grade_transcript.py grades the run; a row is appended to results.md in the label dir.

A failed fixture is re-run once (unless --no-retry); both attempts are kept and reported.
Query text is always written to files, never put on a command line.
`--t2-provider/--t2-model` run Turns 2+ on a different provider (AT-18): Hermes
refuses provider flags on `--resume`, so the resumed session first gets its own
session-only `/model <m> --provider <p>`, and the agent log proves who served each call.
`--auto-match` drops `-s goal-prompt-coach` and wraps the idea as
"help me write a goal prompt for: <idea>" (AT-20, advisory).
Fixtures with `trigger: true` (15-17, AT-21) always run without `-s`: the idea
is already a plain-language request such as "turn this into a /goal: ...".

Stdlib only; dev tooling, not installed with the skill.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_NAME = "goal-prompt-coach"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


GT = _load("grade_transcript")


def find_hermes(explicit=None):
    if explicit:
        return explicit
    for cand in ("hermes", "hermes.exe", "hermes.cmd"):
        p = shutil.which(cand)
        if p:
            return p
    local = os.environ.get("LOCALAPPDATA")
    if local:
        p = Path(local, "hermes", "hermes-agent", ".hermes", "bin", "hermes.exe")
        if p.is_file():
            return str(p)
    raise SystemExit("hermes executable not found; pass --hermes")


def run_turn(hermes, args, query, run_dir, turn, session_id=None, provider=None, model=None,
             preload=True):
    qfile = run_dir / f"query{turn}.txt"
    qfile.write_text(query, encoding="utf-8")
    cmd = [hermes, "-p", args.profile, "chat", "--oneshot", "--format", "stream-json",
           "--source", "tool"]
    if provider:
        cmd += ["--provider", provider]
    if model:
        cmd += ["-m", model]
    if preload:
        cmd += ["-s", SKILL_NAME]
    if session_id:
        cmd += ["--resume", session_id]
    cmd += ["--query-file", str(qfile)]
    t0 = time.time()
    try:
        proc = subprocess.run(cmd, capture_output=True, timeout=args.timeout, cwd=args.cwd,
                              stdin=subprocess.DEVNULL)
        out = proc.stdout.decode("utf-8", errors="replace")
        err = proc.stderr.decode("utf-8", errors="replace")
        rc = proc.returncode
    except subprocess.TimeoutExpired as exc:
        out = (exc.stdout or b"").decode("utf-8", errors="replace")
        err = (exc.stderr or b"").decode("utf-8", errors="replace") + "\nTIMEOUT"
        rc = -1
    (run_dir / f"turn{turn}.jsonl").write_text(out, encoding="utf-8")
    (run_dir / f"turn{turn}.stderr.txt").write_text(err, encoding="utf-8")
    text, sid, deltas = None, None, []
    for ln in out.splitlines():
        ln = ln.strip()
        if not ln.startswith("{"):
            continue
        try:
            ev = json.loads(ln)
        except ValueError:
            continue
        if ev.get("type") == "result":
            text = ev.get("text")
            sid = ev.get("session_id") or sid
        elif ev.get("type") == "text":
            deltas.append(ev.get("text") or "")
    if text is None:
        text = "".join(deltas)
    text = (text or "").replace("\r\n", "\n").strip("\n") + "\n"
    (run_dir / f"turn{turn}.txt").write_text(text, encoding="utf-8")
    with (run_dir / "events.jsonl").open("a", encoding="utf-8") as fh:
        fh.write(json.dumps({"type": "turn_marker", "turn": turn, "exit_code": rc,
                             "seconds": round(time.time() - t0, 1)}) + "\n")
        fh.write(out if out.endswith("\n") or not out else out + "\n")
    return {"rc": rc, "session_id": sid, "seconds": round(time.time() - t0, 1),
            "chars": len(text)}


def actual_models(hermes, args, sid, run_dir, n=0):
    """Export the session and read back which model(s) and billing provider(s) ran it."""
    dest = run_dir / f"session-export-{n}.jsonl"
    try:
        subprocess.run([hermes, "-p", args.profile, "sessions", "export", "--session-id", sid,
                        "--format", "jsonl", "--yes", str(dest)], capture_output=True,
                       timeout=120, cwd=args.cwd, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return {"error": "export timed out"}
    if not dest.is_file():
        return {"error": "export failed"}
    models, billing = set(), set()

    def walk(obj):
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k == "model" and isinstance(v, str) and v:
                    models.add(v)
                elif k == "billing_provider" and isinstance(v, str) and v:
                    billing.add(v)
                else:
                    walk(v)
        elif isinstance(obj, list):
            for v in obj:
                walk(v)

    for ln in dest.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            walk(json.loads(ln))
        except ValueError:
            continue
    return {"models": sorted(models), "billing": sorted(billing)}


def served_calls(args, sid):
    """[model, provider] for each `API call #N` the agent log records for this session."""
    log = Path(args.agent_log) if args.agent_log else (
        Path(os.environ.get("LOCALAPPDATA", "")) / "hermes" / "profiles" / args.profile
        / "logs" / "agent.log")
    if not log.is_file():
        return []
    pat = re.compile(r"\[" + re.escape(sid) + r"\].*API call #\d+: model=(\S+) provider=(\S+)")
    out = []
    for ln in log.read_text(encoding="utf-8", errors="replace").splitlines():
        m = pat.search(ln)
        if m:
            out.append([m.group(1), m.group(2)])
    return out


def run_fixture(hermes, args, fx_path, run_dir):
    fx = GT.parse_fixture(fx_path)
    if run_dir.exists():
        shutil.rmtree(run_dir)
    run_dir.mkdir(parents=True)
    idea = fx["idea"]
    if args.auto_match:
        idea = f"help me write a goal prompt for: {idea}"
    meta = {"fixture": fx_path.name, "provider": args.provider, "model": args.model,
            "t2_provider": args.t2_provider, "t2_model": args.t2_model, "turns": []}
    # Trigger fixtures (AT-21) send the message as plain chat: no `-s` preload, so only
    # the skill index can route it to the coach.
    preload = not (args.auto_match or fx.get("trigger"))
    r1 = run_turn(hermes, args, idea, run_dir, 1, provider=args.provider, model=args.model,
                  preload=preload)
    meta["turns"].append(r1)
    sid = r1["session_id"]
    p2 = args.t2_provider or args.provider
    m2 = args.t2_model if args.t2_provider else args.model
    if fx.get("answers") is not None and not args.auto_match:
        if not sid:
            meta["error"] = "no session id from turn 1"
        else:
            if args.t2_provider:
                # AT-18: Hermes refuses --provider/-m on --resume; switch the resumed
                # session with its own session-only `/model` command instead.
                sw = f"/model {m2} --provider {p2}" if m2 else f"/model --provider {p2}"
                meta["switch"] = run_turn(hermes, args, sw, run_dir, "switch",
                                          session_id=sid, preload=False)
            rp = None if args.t2_provider else p2
            rm = None if args.t2_provider else m2
            # A resumed turn must repeat turn 1's preload choice: Hermes refuses `-s` on
            # --resume when the session was launched without it (plain-chat triggers).
            r2 = run_turn(hermes, args, fx["answers"], run_dir, 2, session_id=sid,
                          provider=rp, model=rm, preload=preload)
            meta["turns"].append(r2)
            if fx.get("revision"):
                r3 = run_turn(hermes, args, fx["revision"], run_dir, 3,
                              session_id=r2["session_id"] or sid, provider=rp, model=rm,
                              preload=preload)
                meta["turns"].append(r3)
    meta["session_id"] = sid
    sids = list(dict.fromkeys(t["session_id"] for t in meta["turns"] if t.get("session_id")))
    meta["actual"] = {"models": [], "billing": []}
    for n, s in enumerate(sids):
        a = actual_models(hermes, args, s, run_dir, n)
        for k in ("models", "billing"):
            meta["actual"][k] = sorted(set(meta["actual"][k]) | set(a.get(k, [])))
        if a.get("error"):
            meta["actual"]["error"] = a["error"]
    (run_dir / "meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    if args.auto_match:
        calls = GT.tool_calls(run_dir / "events.jsonl") or []
        loaded = any(c[0] == "skill_view" and isinstance(c[1], dict)
                     and c[1].get("name") == SKILL_NAME for c in calls)
        t1 = (run_dir / "turn1.txt").read_text(encoding="utf-8")
        shaped = all(lab in t1 for lab in GT.TURN1_LABELS[:3])
        g = GT.Grade()
        g.check("auto_skill_loaded", loaded, f"skill_view({SKILL_NAME}) "
                + ("called" if loaded else "not called"))
        g.check("auto_turn1_shape", shaped, "Turn-1 labels " + ("present" if shaped else "absent"))
    else:
        g = GT.grade_run(run_dir, fx)
    # A provider error can silently fall back to another provider; prove which model ran.
    want = {m for m in (args.model, m2 if fx.get("answers") is not None else None) if m}
    got = set(meta["actual"].get("models", []))
    g.check("provider_actual", bool(got) and (not want or got <= want),
            f"session models {sorted(got)}, billing {meta['actual'].get('billing', [])}"
            + (f"; requested {sorted(want)}" if want else ""))
    if args.t2_provider and sid:
        # The export keeps the launch billing provider; the agent log records
        # the model and provider that served each API call of the session.
        calls = served_calls(args, sid)
        (run_dir / "served-calls.json").write_text(json.dumps(calls, indent=1),
                                                   encoding="utf-8")
        t2_pair = [args.t2_model, args.t2_provider]
        g.check("t2_served_by_switched_provider",
                bool(calls) and calls[-1] == t2_pair and calls[0][1] == args.provider,
                f"API calls (model, provider) in order: {calls}")
    (run_dir / "grade.json").write_text(json.dumps(g.rows, indent=1), encoding="utf-8")
    return g, meta


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--profile", required=True)
    ap.add_argument("--provider", required=True)
    ap.add_argument("--model")
    ap.add_argument("--t2-provider")
    ap.add_argument("--t2-model")
    ap.add_argument("--fixtures", help="comma-separated fixture numbers, e.g. 01,02")
    ap.add_argument("--label", help="run label (default: provider name)")
    ap.add_argument("--out", help="output root (default tests/runs/<date>)")
    ap.add_argument("--hermes")
    ap.add_argument("--cwd", help="working directory for hermes (default: a scratch dir)")
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--auto-match", action="store_true")
    ap.add_argument("--no-retry", action="store_true")
    ap.add_argument("--agent-log", help="profile agent.log for the AT-18 switch check "
                    "(default %%LOCALAPPDATA%%/hermes/profiles/<profile>/logs/agent.log)")
    args = ap.parse_args(argv)

    hermes = find_hermes(args.hermes)
    date = _dt.date.today().isoformat()
    label = args.label or args.provider
    out = Path(args.out) if args.out else ROOT / "tests" / "runs" / date
    label_dir = out / label
    label_dir.mkdir(parents=True, exist_ok=True)
    if not args.cwd:
        scratch = label_dir / "_cwd"
        scratch.mkdir(exist_ok=True)
        args.cwd = str(scratch)
    wanted = set(args.fixtures.split(",")) if args.fixtures else None
    fixtures = sorted((ROOT / "tests" / "fixtures").glob("[0-9][0-9]-*.md"))
    fixtures = [f for f in fixtures if (wanted is None or f.name[:2] in wanted)]
    if wanted is None:
        fixtures = [f for f in fixtures if not GT.parse_fixture(f).get("interactive")]

    summary = []
    results_md = label_dir / "results.md"
    if not results_md.exists():
        model_txt = args.model or "(profile default)"
        results_md.write_text(
            f"# Run {label} ({date})\n\nprovider `{args.provider}`, model `{model_txt}`"
            + (f"; turns 2+ on `{args.t2_provider}` / "
                                         f"`{args.t2_model}`" if args.t2_provider else "")
            + "\n\n| fixture | attempt | result | failed checks | run dir |\n|---|---|---|---|---|\n",
            encoding="utf-8")
    for fx in fixtures:
        attempts = 1 if args.no_retry else 2
        for attempt in range(1, attempts + 1):
            run_dir = label_dir / f"{fx.stem}" / f"attempt-{attempt}"
            print(f"[{label}] {fx.name} attempt {attempt} ...", flush=True)
            g, meta = run_fixture(hermes, args, fx, run_dir)
            failed = [r["id"] for r in g.failed]
            status = "pass" if not failed else "fail"
            secs = sum(t["seconds"] for t in meta["turns"])
            print(f"[{label}] {fx.name} attempt {attempt}: {status.upper()} ({secs:.0f}s)"
                  + (f" failed: {failed}" if failed else ""), flush=True)
            rel = run_dir.relative_to(ROOT).as_posix() if run_dir.is_relative_to(ROOT) \
                else str(run_dir)
            with results_md.open("a", encoding="utf-8") as fh:
                fh.write(f"| {fx.stem} | {attempt} | {status} | {', '.join(failed) or '-'} "
                         f"| `{rel}` |\n")
            summary.append({"fixture": fx.stem, "attempt": attempt, "result": status,
                            "failed": failed, "run_dir": rel, "seconds": secs})
            if status == "pass":
                break
    (label_dir / f"summary-{int(time.time())}.json").write_text(json.dumps(summary, indent=1),
                                                                 encoding="utf-8")
    final = {}
    for s in summary:
        final[s["fixture"]] = s["result"]
    bad = [k for k, v in final.items() if v != "pass"]
    print(f"\n[{label}] {len(final) - len(bad)}/{len(final)} fixtures pass"
          + (f"; failing: {bad}" if bad else ""))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
