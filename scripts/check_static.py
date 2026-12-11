#!/usr/bin/env python3
"""Static checks for the skill (no model needed). Exit 0 when S-01..S-06 all pass.

Usage:
    python -I scripts/check_static.py

S-01  provider-neutrality and style patterns (rules R1, R2, R3, R4, R7, R9) over skills/**
S-02  SKILL.md frontmatter: name, semver version, short "Use when ..." description
S-03  every references/... path named in SKILL.md exists; every reference file is named;
      the skill ships no scripts/ directory
S-04  every repo text file is UTF-8 without BOM and uses LF line endings
S-05  check_hermes_render.py passes on tests/golden/hermes-render-01.txt
S-06  the fixed strings the grader matches on appear verbatim in the skill

Stdlib only; dev tooling, not installed with the skill.
"""
from __future__ import annotations

import importlib.util
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "goal-prompt-coach"
SKILL_MD = SKILL / "SKILL.md"
SKIP_DIRS = {".git", "runs", "__pycache__"}
TEXT_SUFFIXES = {".md", ".py", ".txt", ".yaml", ".yml", ".json", ""}

RULES = {
    "R1 vendor/model name": re.compile(
        r"\b(claude|anthropic|openai|gpt|codex|gemini|grok|llama|qwen|mistral|deepseek|"
        r"sonnet|opus|haiku|fable)\b", re.I),
    "R2 provider API field": re.compile(
        r"tool_use|function_call|<function_calls>|<invoke|reasoning_effort|\btemperature\b|"
        r"max_tokens|api_mode|reasoning_extraction"),
    "R3 other harness syntax": re.compile(
        r"\$ARGUMENTS|\$\{CLAUDE_PLUGIN_ROOT\}|argument-hint|disable-model-invocation|"
        r"allow_implicit_invocation|agents/openai\.yaml|\$goal-prompt-coach|/goal-coach\b"),
    "R4 model/effort/mode advice": re.compile(
        r"(?<![\w/])/(model|effort)\b|\bauto mode\b|\breasoning level\b", re.I),
    "R7 role marker": re.compile(r"^\s*(system|assistant|user|human):", re.I | re.M),
    "R7 shouting": re.compile(r"\b(CRITICAL|MUST|IMPORTANT|NEVER|ALWAYS|WARNING)\b"),
    "R7 emoji": re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F]"),
    "R9 internal label": re.compile(
        r"\b(D\d{1,2}|A\d|L\d+(-fix|-rework)?|Architecture [A-Z])\b|\bt_[0-9a-f]{8}\b"),
}
TAG_RE = re.compile(r"</?[A-Za-z][\w-]*(\s[^<>]*)?/?>|<[^<>\n`]*>")
REF_RE = re.compile(r"references/[\w./-]+\.md")


def strip_code(text):
    """Text with fenced blocks and inline code spans blanked (line numbers kept)."""
    out, in_fence, fence = [], False, ""
    for ln in text.split("\n"):
        m = re.match(r"^\s*(```+|~~~+)", ln)
        if m and not in_fence:
            in_fence, fence = True, m.group(1)[:3]
            out.append("")
            continue
        if in_fence:
            if ln.strip().startswith(fence):
                in_fence = False
            out.append("")
            continue
        out.append(ln)
    # Inline code spans (may wrap lines; `` double `` spans may hold single backticks).
    return re.sub(r"(`+)(.+?)\1", lambda m: "\n" * m.group(0).count("\n"),
                  "\n".join(out), flags=re.S)


def hits(rx, text):
    res = []
    for m in rx.finditer(text):
        line = text.count("\n", 0, m.start()) + 1
        res.append((line, m.group(0)))
    return res


def s01():
    problems = []
    for f in sorted(SKILL.rglob("*")):
        if not f.is_file():
            continue
        text = f.read_text(encoding="utf-8")
        rel = f.relative_to(ROOT).as_posix()
        for name, rx in RULES.items():
            for line, s in hits(rx, text):
                problems.append(f"{rel}:{line}: {name}: {s!r}")
        for line, s in hits(TAG_RE, strip_code(text)):
            problems.append(f"{rel}:{line}: R7 tag or fill-in outside a template: {s!r}")
    return problems


def parse_frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None
    data = {}
    for ln in m.group(1).split("\n"):
        km = re.match(r"^([a-z_]+):\s*(.*)$", ln)
        if km:
            v = km.group(2).strip()
            if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
                v = v[1:-1]
            data[km.group(1)] = v
    return data


def s02():
    fm = parse_frontmatter(SKILL_MD.read_text(encoding="utf-8"))
    if fm is None:
        return ["SKILL.md: no frontmatter"]
    p = []
    if fm.get("name") != "goal-prompt-coach":
        p.append(f"name is {fm.get('name')!r}")
    if not re.fullmatch(r"\d+\.\d+\.\d+", fm.get("version", "")):
        p.append(f"version {fm.get('version')!r} is not semver")
    d = fm.get("description", "")
    if len(d) > 60 or not d.startswith("Use when "):
        p.append(f"description ({len(d)} chars) must be <=60 and start 'Use when ': {d!r}")
    for k in ("license", "author"):
        if not fm.get(k):
            p.append(f"frontmatter has no {k}")
    for banned in ("requires_toolsets", "requires_tools", "required_environment_variables"):
        if banned in SKILL_MD.read_text(encoding="utf-8").split("---", 2)[1]:
            p.append(f"frontmatter must not set {banned}")
    return p


def s03():
    text = SKILL_MD.read_text(encoding="utf-8")
    named = set(REF_RE.findall(text))
    p = [f"SKILL.md names missing file {r}" for r in sorted(named) if not (SKILL / r).is_file()]
    for f in sorted((SKILL / "references").rglob("*")):
        if f.is_file():
            rel = f.relative_to(SKILL).as_posix()
            if rel not in named:
                p.append(f"{rel} is not named in SKILL.md")
    if (SKILL / "scripts").exists():
        p.append("the skill must not ship a scripts/ directory")
    extra = [f.relative_to(SKILL).as_posix() for f in SKILL.rglob("*")
             if f.is_file() and f.suffix != ".md"]
    if extra:
        p.append(f"non-markdown files in the skill: {extra}")
    return p


def repo_files():
    for f in ROOT.rglob("*"):
        if f.is_file() and not (set(f.relative_to(ROOT).parts) & SKIP_DIRS):
            yield f


def s04():
    p = []
    for f in sorted(repo_files()):
        if f.suffix.lower() not in TEXT_SUFFIXES:
            continue
        raw = f.read_bytes()
        rel = f.relative_to(ROOT).as_posix()
        if raw.startswith(b"\xef\xbb\xbf"):
            p.append(f"{rel}: BOM")
        if b"\r\n" in raw:
            p.append(f"{rel}: CRLF line endings")
        try:
            raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            p.append(f"{rel}: not UTF-8 ({exc})")
    return p


def s05():
    r = subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "check_hermes_render.py"),
                        str(ROOT / "tests" / "golden" / "hermes-render-01.txt")],
                       capture_output=True, text=True)
    return [] if r.returncode == 0 else [f"check_hermes_render failed:\n{r.stdout}{r.stderr}"]


def s06():
    spec = importlib.util.spec_from_file_location("grade_transcript",
                                                  ROOT / "scripts" / "grade_transcript.py")
    assert spec is not None and spec.loader is not None
    gt = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gt)
    skill = SKILL_MD.read_text(encoding="utf-8")
    hermes = (SKILL / "references" / "targets" / "hermes.md").read_text(encoding="utf-8")
    other = (SKILL / "references" / "targets" / "other-goal-runtime.md").read_text(
        encoding="utf-8")
    p = []
    for lab in gt.TURN1_LABELS + [gt.QUESTIONS_LABEL, gt.Q1_START]:
        if lab not in skill:
            p.append(f"Turn-1 string not in SKILL.md: {lab!r}")
    for fl in gt.HERMES_FIXED_LINES:
        for name, txt in (("SKILL.md", skill), ("targets/hermes.md", hermes)):
            if fl not in txt:
                p.append(f"Hermes fixed line not in {name}: {fl[:50]!r}")
    budget = "stop when: also stop with that report if <N> turns pass before every check " \
             "passes; it is not done."
    for name, txt in (("SKILL.md", skill), ("targets/hermes.md", hermes)):
        if budget not in txt:
            p.append(f"budget line not in {name}")
        if not gt.HERMES_BUDGET_RE.search(budget.replace("<N>", "20")):
            p.append("grader budget regex does not match the skill's budget line")
    for fl in gt.OTHER_FIXED_LINES + gt.OTHER_HEADINGS:
        if fl not in other:
            p.append(f"other-runtime fixed text not in target file: {fl[:50]!r}")
    for s in (gt.HANDOFF_GOAL_START.rstrip(), gt.HANDOFF_S2_GOAL):
        if s not in skill or s not in hermes:
            p.append(f"handoff text not in skill/target: {s!r}")
    if f"stop after {gt.HERMES_DEFAULT_BUDGET} turns" not in hermes:
        p.append("Hermes default budget in grader differs from targets/hermes.md")
    if f"stop after {gt.OTHER_DEFAULT_BUDGET} turns" not in other:
        p.append("other-runtime default budget in grader differs from its target file")
    return p


def main():
    checks = [("S-01 neutrality and style", s01), ("S-02 frontmatter", s02),
              ("S-03 file references", s03), ("S-04 encoding and line endings", s04),
              ("S-05 golden Hermes render", s05), ("S-06 grader/skill drift", s06)]
    failed = 0
    for name, fn in checks:
        problems = fn()
        print(f"{'PASS' if not problems else 'FAIL'}  {name}")
        for pr in problems:
            print(f"      {pr}")
        failed += bool(problems)
    print(f"\n{len(checks) - failed}/{len(checks)} static checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
