#!/usr/bin/env python3
"""Check a Hermes `/goal` block the way Hermes itself will parse it.

Usage:
    python -I scripts/check_hermes_render.py <file> [--hermes-dir DIR] [--embedded]

<file> holds either the bare block (first line `/goal ...`) or a whole reply;
in the second case the first fenced block is checked.

The real `hermes_cli.goals.parse_contract` is imported from --hermes-dir
(default: %LOCALAPPDATA%/hermes/hermes-agent, or ~/.hermes/hermes-agent).
If that import fails, an embedded copy of the parser is used instead; it is
pinned to the Hermes version below. Exit 0 when every check passes.

Stdlib only. Dev tooling: nothing here is installed with the skill.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

EMBEDDED_VERSION = "Hermes Agent v1.0.0 (2026.9.24)"

HEADLINE_MAX = 1900   # the judge reads the headline cut to 2,000 chars
CONTRACT_MAX = 2200   # the judge reads the contract block cut to 2,500 chars
BLOCK_MAX = 3800
REQUIRED_FIELDS = ("verification", "constraints", "boundaries", "stop_when")
INTENDED_FIELD_RE = re.compile(r"^(verify|constraints|boundaries|stop when):\s*\S")

# --- embedded copy of hermes_cli/goals.py (pinned to EMBEDDED_VERSION) ---------------
_EMB_FIELDS = ("outcome", "verification", "constraints", "boundaries", "stop_when")
_EMB_LABELS = {
    "outcome": "Outcome", "verification": "Verification", "constraints": "Constraints",
    "boundaries": "Boundaries", "stop_when": "Stop when blocked",
}
_EMB_ALIASES = {
    "outcome": "outcome", "goal": "outcome", "done": "outcome", "done when": "outcome",
    "verification": "verification", "verify": "verification", "verified by": "verification",
    "evidence": "verification", "proof": "verification",
    "constraints": "constraints", "constraint": "constraints", "preserve": "constraints",
    "must not": "constraints", "do not change": "constraints",
    "boundaries": "boundaries", "boundary": "boundaries", "scope": "boundaries",
    "allowed": "boundaries", "files": "boundaries",
    "stop when": "stop_when", "stop_when": "stop_when", "blocked": "stop_when",
    "stop if blocked": "stop_when", "give up when": "stop_when",
}


class _EmbContract:
    def __init__(self, **kw):
        for f in _EMB_FIELDS:
            setattr(self, f, kw.get(f, ""))

    def render_block(self):
        return "\n".join(f"- {_EMB_LABELS[f]}: {getattr(self, f).strip()}"
                         for f in _EMB_FIELDS if getattr(self, f).strip())


def _emb_parse_contract(text):
    if not text:
        return "", _EmbContract()
    headline_parts, fields = [], {f: [] for f in _EMB_FIELDS}
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if ":" in line:
            prefix, _, value = line.partition(":")
            key = _EMB_ALIASES.get(prefix.strip().lower())
            if key is not None and value.strip():
                fields[key].append(value.strip())
                continue
        headline_parts.append(line)
    contract = _EmbContract(**{f: " ".join(v).strip() for f, v in fields.items()})
    return " ".join(headline_parts).strip(), contract
# --------------------------------------------------------------------------------------


def default_hermes_dir():
    local = os.environ.get("LOCALAPPDATA")
    if local and Path(local, "hermes", "hermes-agent").is_dir():
        return str(Path(local, "hermes", "hermes-agent"))
    return str(Path.home() / ".hermes" / "hermes-agent")


def load_parser(hermes_dir=None, embedded=False):
    """Return (parse_contract, aliases, source_description)."""
    if not embedded:
        hdir = hermes_dir or default_hermes_dir()
        if Path(hdir, "hermes_cli", "goals.py").is_file():
            sys.path.insert(0, hdir)
            try:
                from hermes_cli import goals  # type: ignore
                return goals.parse_contract, dict(goals._CONTRACT_ALIASES), \
                    f"live parser from {hdir}"
            except Exception as exc:  # noqa: BLE001 - any import failure falls back
                print(f"note: live parser import failed ({exc.__class__.__name__}: {exc}); "
                      f"using embedded copy", file=sys.stderr)
            finally:
                if sys.path and sys.path[0] == hdir:
                    sys.path.pop(0)
    return _emb_parse_contract, dict(_EMB_ALIASES), f"embedded parser ({EMBEDDED_VERSION})"


FENCE_RE = re.compile(r"^\s*(```+|~~~+)")


def extract_block(text):
    """The first fenced block's body, or the text itself if it has no fence."""
    text = text.replace("\r\n", "\n")
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        m = FENCE_RE.match(ln)
        if m:
            fence = m.group(1)
            body = []
            for ln2 in lines[i + 1:]:
                if ln2.strip().startswith(fence[:3]) and ln2.strip().strip(fence[0]) == "":
                    return "\n".join(body)
                body.append(ln2)
            return "\n".join(body)
    return text.strip("\n")


def consumed_as_field(line, aliases):
    s = line.strip()
    if ":" not in s:
        return None
    prefix, _, value = s.partition(":")
    key = aliases.get(prefix.strip().lower())
    return key if key is not None and value.strip() else None


def check_block(block, parser=None):
    """Return (problems, stats). problems is a list of strings; empty means pass."""
    parse_contract, aliases, source = parser or load_parser()
    problems = []
    block = block.replace("\r\n", "\n").strip("\n")
    lines = block.split("\n")
    if not lines or not lines[0].startswith("/goal "):
        problems.append("first line does not start with '/goal '")
    goal_text = block[len("/goal "):] if block.startswith("/goal ") else block
    headline, contract = parse_contract(goal_text)
    rendered = contract.render_block()

    stats = {"parser": source, "block_chars": len(block), "headline_chars": len(headline),
             "contract_chars": len(rendered)}
    if len(headline) > HEADLINE_MAX:
        problems.append(f"headline is {len(headline)} chars (max {HEADLINE_MAX})")
    if len(rendered) > CONTRACT_MAX:
        problems.append(f"rendered contract is {len(rendered)} chars (max {CONTRACT_MAX})")
    if len(block) > BLOCK_MAX:
        problems.append(f"whole block is {len(block)} chars (max {BLOCK_MAX})")
    for f in REQUIRED_FIELDS:
        if not getattr(contract, f, "").strip():
            problems.append(f"contract field {f!r} is empty")
    if getattr(contract, "outcome", "").strip():
        problems.append("a line was parsed as an 'outcome' field (reserved prefix in headline)")

    consumed = [i for i, ln in enumerate(lines) if consumed_as_field(ln, aliases)]
    intended = [i for i, ln in enumerate(lines) if INTENDED_FIELD_RE.match(ln)]
    first_field = intended[0] if intended else None
    if first_field is not None:
        early = [lines[i].strip()[:60] for i in consumed if i < first_field]
        if early:
            problems.append(f"reserved prefix before the first field line: {early}")
        trailing = [lines[i].strip()[:60] for i in range(first_field, len(lines))
                    if lines[i].strip() and i not in intended]
        if trailing:
            problems.append(f"non-field lines after the first field line: {trailing}")
    if len(intended) != len(consumed):
        problems.append(f"{len(intended)} intended field line(s) but parser consumed "
                        f"{len(consumed)}")
    stats["field_lines"] = len(intended)
    stats["fields"] = {f: len(getattr(contract, f, "")) for f in REQUIRED_FIELDS}
    return problems, stats


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("file")
    ap.add_argument("--hermes-dir", default=None)
    ap.add_argument("--embedded", action="store_true", help="force the embedded parser")
    args = ap.parse_args(argv)
    text = Path(args.file).read_text(encoding="utf-8")
    parser = load_parser(args.hermes_dir, args.embedded)
    problems, stats = check_block(extract_block(text), parser)
    print(f"parser: {stats['parser']}")
    print(f"block {stats['block_chars']} chars, headline {stats['headline_chars']}, "
          f"contract {stats['contract_chars']}, field lines {stats['field_lines']}")
    for p in problems:
        print(f"FAIL: {p}")
    print("PASS" if not problems else f"{len(problems)} problem(s)")
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
