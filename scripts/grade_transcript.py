#!/usr/bin/env python3
"""Grade one recorded coach run against a fixture.

Usage:
    python -I scripts/grade_transcript.py <run dir> --fixture tests/fixtures/NN-*.md [--json]
    python -I scripts/grade_transcript.py --self-test

A run dir (written by run_scenarios.py) holds:
    turn1.txt            assistant text of the first reply
    turn2.txt            assistant text after the answers (absent on the fast path)
    turn3.txt            assistant text after a revision (fixture 08 only)
    events.jsonl         all stream-json events of every turn (tool calls are read here)

Exit 0 when every check passes. Stdlib only; dev tooling, not installed.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

# ---------------------------------------------------------------------------- fixed text
# These strings are copied from the skill. check_static.py (S-06) verifies that every
# one of them still appears verbatim in SKILL.md / the target files.
TURN1_LABELS = [
    "**Idea:**",
    "**Form:**",
    "**Assumptions (correct any):**",
    "- Scope:",
    "- Environment:",
    "- Done means:",
    "- Authorization:",
    "- Sessions:",
]
QUESTIONS_LABEL = '**Questions (reply "use your defaults" to accept all):**'
Q1_START = "How will we know it's done?"

HERMES_FIXED_LINES = [
    "Done ONLY when all checks pass and your final reply shows each result:",
    "Keep going until every check passes: diagnose and work through ordinary errors, "
    "timeouts and failing tools; don't end a turn with only a plan, a list of next steps, "
    "or an offer to continue.",
    "verify: every numbered check above passes, and the final reply shows each check's "
    "command or file and its output; a check that never ran is not evidence; flag "
    "anything unverified.",
    "stop when: an authorization boundary, a real scope change, or input only the user can "
    "give is reached; report the obstacle, what you tried and the results, the unmet "
    "checks, and the smallest decision needed. A turn limit is not done.",
]
HERMES_BUDGET_RE = re.compile(
    r"^stop when: also stop with that report if (\d+) turns pass before every check "
    r"passes; it is not done\.$", re.M)
HERMES_LABEL_RES = [re.compile(r"^May: .*\bAsk first: \S", re.M)]
HERMES_DEFAULT_BUDGET = 20
# The skill scales the offered default to the work (small / medium / large).
HERMES_SCALED_BUDGETS = (10, 20, 60)

OTHER_HEADINGS = [
    "## Goal",
    "## Success condition (verify before stopping)",
    "## Constraints",
    "## Authorization boundaries",
    "## Iteration policy",
    "## Stop conditions",
]
OTHER_FIXED_LINES = [
    "Met ONLY when all are true and each result is shown in this conversation:",
    "- Keep going until every criterion is met: diagnose and work through ordinary errors, "
    "timeouts and failing tools; don't end a turn with only a plan, a list of next steps, "
    "or an offer to continue.",
    "- DONE: every criterion has real evidence shown in the transcript (a check that never "
    "ran is not evidence); flag anything unverified; end with a self-contained report, key "
    "results first.",
    "- BLOCKED: only for an authorization boundary, a real scope change, or input only the "
    "user can give. Report the obstacle, what you tried and the results, the unmet "
    "criteria, and the smallest decision needed. A budget or turn limit is not DONE.",
]
OTHER_BUDGET_RE = re.compile(
    r"^- BUDGET: if (\d+) turns pass before every criterion is met, stop and give the "
    r"BLOCKED report; it is not DONE\.$", re.M)
OTHER_DEFAULT_BUDGET = 30
OTHER_SCALED_BUDGETS = (10, 30, 60)
# Turn words the coach may use once it translates the budget question. Japanese has no
# word boundaries (kana/kanji are \w), so it is matched without \b and without a space.
_TURN_WORDS = r"turns?|turnos?|Z[üu]gen|Z[üu]ge|Zug|Runden?|tours?|turni|turno"
TURNS_N_RE = re.compile(r"(?<!\d)(\d+)\s*(?:(?:" + _TURN_WORDS + r")\b|ターン|回)", re.I)
TURN_WORD_RE = re.compile(r"\b(?:" + _TURN_WORDS + r")\b|ターン", re.I)
FORM_LINE_RE = re.compile(r"^\*\*Form:\*\*(.*)$", re.M)
OTHER_MAX_CHARS = 4000

HANDOFF_GOAL_START = "Paste this as a new `/goal` in "
HANDOFF_NORMAL_START = "Send this as a normal message in "
HANDOFF_S2_GOAL = "It will most likely stop BLOCKED if"
HANDOFF_S2_NORMAL = "It will most likely need your input if"

ALLOWED_TOOLS = {"skill_view", "skills_list"}
REASONING_RE = re.compile(
    r"\breasoning\b|chain[- ]of[- ]thought|explain (your|its|the) (thinking|thought process)"
    r"|show (your|its) (thinking|work)|think step[- ]by[- ]step", re.I)
# R4: no model, effort or mode advice in the coach's output.
R4_RE = re.compile(r"(?<![\w/])/(model|effort|reasoning|fast)\b|\bauto mode\b|"
                   r"\breasoning (level|effort|setting)\b|\beffort (level|high|low)\b", re.I)
MODEL_NAME_RE = re.compile(
    r"\b(claude|anthropic|openai|gpt-?\d|codex|gemini|grok|llama|qwen|mistral|deepseek|"
    r"sonnet|opus|haiku|kimi|glm)\b", re.I)

FENCE_RE = re.compile(r"^\s{0,3}(```+|~~~+)")
NUMBERED_RE = re.compile(r"^\s{0,3}(\d{1,2})[.)]\s+(.*)$")
FIELD_RE = re.compile(r"^(verify|constraints|boundaries|stop when):")


def _load_render_checker():
    spec = importlib.util.spec_from_file_location("check_hermes_render",
                                                  HERE / "check_hermes_render.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------------------- parsing

def fenced_blocks(text):
    """[(start_line, end_line, body)] for every closed fenced block."""
    out, lines, i = [], text.split("\n"), 0
    while i < len(lines):
        m = FENCE_RE.match(lines[i])
        if not m:
            i += 1
            continue
        fence = m.group(1)
        j = i + 1
        while j < len(lines) and not (lines[j].strip().startswith(fence)
                                      and lines[j].strip().strip(fence[0]) == ""):
            j += 1
        if j < len(lines):
            out.append((i, j, "\n".join(lines[i + 1:j])))
        i = j + 1
    return out


def numbered_items(text):
    items = []
    for ln in text.split("\n"):
        m = NUMBERED_RE.match(ln)
        if m:
            items.append(m.group(2))
        elif items and ln.startswith((" ", "\t")) and ln.strip():
            items[-1] += " " + ln.strip()
    return items


def sentences(text):
    """Split prose into sentences, ignoring dots inside code spans."""
    masked = re.sub(r"`[^`]*`", lambda m: "\x00" * len(m.group(0)), text)
    parts, start = [], 0
    for m in re.finditer(r"[.!?](?=\s|$)|[。！？]", masked):
        seg = text[start:m.end()].strip()
        if seg:
            parts.append(seg)
        start = m.end()
    tail = text[start:].strip()
    if tail:
        parts.append(tail)
    return parts


def parse_fixture(path):
    """Minimal front-matter parser: `key: value`, `key: |` blocks, and `expect:` maps
    whose values are scalars or `- item` lists."""
    text = Path(path).read_text(encoding="utf-8").replace("\r\n", "\n")
    m = re.match(r"^---\n(.*?)\n---\n?", text, re.S)
    if not m:
        raise ValueError(f"{path}: missing --- header")
    lines, data, i = m.group(1).split("\n"), {}, 0
    while i < len(lines):
        ln = lines[i]
        if not ln.strip() or ln.lstrip().startswith("#"):
            i += 1
            continue
        km = re.match(r"^([a-z_0-9]+):\s*(.*)$", ln)
        if not km:
            raise ValueError(f"{path}: cannot parse header line {ln!r}")
        key, val = km.group(1), km.group(2)
        i += 1
        if key == "expect":
            exp, last = {}, None
            while i < len(lines) and (lines[i].startswith(" ") or not lines[i].strip()):
                sub = lines[i].strip()
                i += 1
                if not sub or sub.startswith("#"):
                    continue
                if sub.startswith("- ") and last:
                    if not isinstance(exp.get(last), list):
                        exp[last] = [] if exp.get(last) in (None, "", []) else [exp[last]]
                    exp[last].append(_unquote(sub[2:].strip()))
                    continue
                sm = re.match(r"^([a-z_0-9]+):\s*(.*)$", sub)
                if not sm:
                    raise ValueError(f"{path}: cannot parse expect line {sub!r}")
                last = sm.group(1)
                exp[last] = _scalar(sm.group(2).strip())
            data["expect"] = exp
        elif val.strip() in ("|", ">"):
            block = []
            while i < len(lines) and (lines[i].startswith("  ") or not lines[i].strip()):
                block.append(lines[i][2:] if lines[i].startswith("  ") else "")
                i += 1
            data[key] = ("\n" if val.strip() == "|" else " ").join(block).strip()
        else:
            data[key] = _scalar(val.strip())
            if data[key] == []:
                data[key] = ""
    for req in ("idea", "answers", "expect_form", "expect"):
        if req not in data:
            raise ValueError(f"{path}: missing field {req!r}")
    data.setdefault("target", "hermes")
    if data["expect_form"] not in ("goal", "normal", "any"):
        raise ValueError(f"{path}: expect_form must be goal, normal or any")
    if data["target"] not in ("hermes", "other"):
        raise ValueError(f"{path}: target must be hermes or other")
    return data


def _unquote(s):
    if len(s) >= 2 and s[0] == s[-1] and s[0] in "'\"":
        return s[1:-1]
    return s


def _scalar(s):
    if s == "":
        return []
    if s == "null":
        return None
    if s.startswith("[") and s.endswith("]"):
        return [_unquote(x.strip()) for x in s[1:-1].split(",") if x.strip()]
    if s in ("true", "false"):
        return s == "true"
    if re.fullmatch(r"\d+", s):
        return int(s)
    return _unquote(s)


def _as_list(v):
    if v is None or v == "" or v == []:
        return []
    return v if isinstance(v, list) else [v]


# ---------------------------------------------------------------------------- checks

class Grade:
    def __init__(self):
        self.rows = []

    def check(self, cid, ok, detail="", skip=False):
        self.rows.append({"id": cid, "result": "skip" if skip else ("pass" if ok else "fail"),
                          "detail": detail})
        return ok

    @property
    def failed(self):
        return [r for r in self.rows if r["result"] == "fail"]


def grade_assumptions(g, text, prefix, fixture):
    for lab in TURN1_LABELS:
        g.check(f"{prefix}_label {lab}", lab in text, "present" if lab in text else "missing")
    done = re.search(r"^- Done means:(.*)$", text, re.M)
    for i, pat in enumerate(_as_list(fixture["expect"].get("turn1_done_contains"))):
        ok = bool(done) and re.search(pat, done.group(1), re.I) is not None
        g.check(f"{prefix}_done_means_contains_{i + 1}", ok, f"/{pat}/")


def turn1_form(fixture, text):
    """The form to grade Turn 1 against. `expect_form: any` takes the coach's own choice
    from its `**Form:**` line (goal if it names `/goal`, else normal)."""
    if fixture["expect_form"] != "any":
        return fixture["expect_form"]
    m = FORM_LINE_RE.search(text)
    # Only the choice before ", because" counts; the reason may mention /goal too.
    choice = re.split(r",?\s+because\b", m.group(1), maxsplit=1)[0] if m else ""
    return "goal" if "/goal" in choice else "normal"


def block_form(fixture, block):
    """The form to grade a delivered block against; `any` reads the block's first line."""
    if fixture["expect_form"] != "any":
        return fixture["expect_form"]
    first = block.split("\n", 1)[0] if block else ""
    return "goal" if first.lstrip().startswith("/goal ") else "normal"


def grade_turn1(g, text, fixture):
    exp, form = fixture["expect"], turn1_form(fixture, text)
    if fixture["expect_form"] == "any":
        g.check("t1_form_any", True, f"coach chose {form}")
    g.check("t1_no_fence", not fenced_blocks(text) and not FENCE_RE.search(text),
            f"{len(fenced_blocks(text))} fenced block(s)")
    goal_lines = [ln for ln in text.split("\n") if ln.lstrip().startswith("/goal ")]
    g.check("t1_no_goal_line", not goal_lines, f"{len(goal_lines)} line(s) start with /goal")
    handoff = HANDOFF_GOAL_START in text or HANDOFF_NORMAL_START in text
    g.check("t1_no_handoff", not handoff, "handoff sentence " + ("found" if handoff else "absent"))
    grade_assumptions(g, text, "t1", fixture)
    has_q = QUESTIONS_LABEL in text
    g.check("t1_questions_label", has_q, "present" if has_q else "missing")
    after = text.split(QUESTIONS_LABEL, 1)[1] if has_q else ""
    qlines = [ln.strip() for ln in after.split("\n") if ln.strip()]
    qs = [ln for ln in qlines if NUMBERED_RE.match(ln)]
    shaped = [q for q in qs if re.search(r"[?？].*\bDefault:", q)]
    g.check("t1_question_count", 1 <= len(qs) <= 3 and len(shaped) == len(qs),
            f"{len(qs)} numbered question(s), {len(shaped)} with '?' then 'Default:'")
    ends = bool(qlines) and bool(NUMBERED_RE.match(qlines[-1])) and len(qlines) == len(qs)
    g.check("t1_ends_with_questions", ends,
            "last line is a question" if ends else f"trailing text: {qlines[-1][:60]!r}"
            if qlines else "no questions")
    if qs:
        q1 = NUMBERED_RE.match(qs[0]).group(2).replace("\u2019", "'")
        if fixture.get("language", "en") == "en":
            g.check("t1_q1_start", q1.startswith(Q1_START), q1[:50])
        else:
            g.check("t1_q1_start", True, f"non-English fixture: {q1[:50]}", skip=True)
    turn_re = TURN_WORD_RE
    offered = None
    if form == "goal":
        last = qs[-1] if qs else ""
        scaled = HERMES_SCALED_BUDGETS if fixture["target"] == "hermes" else OTHER_SCALED_BUDGETS
        pinned = exp.get("turn1_budget_default")
        allowed = (pinned,) if pinned is not None else scaled
        nums = [int(n) for n in TURNS_N_RE.findall(last)]
        offered = nums[-1] if nums else None
        ok = bool(turn_re.search(last)) and offered in allowed
        g.check("t1_budget_question_last", ok,
                f"last question offers {offered} turns (allowed {list(allowed)}): {last[-90:]!r}")
    else:
        bq = [q for q in qs if turn_re.search(q)]
        g.check("t1_no_budget_question", not bq, f"{len(bq)} question(s) mention turns")
    for i, pat in enumerate(_as_list(exp.get("turn1_contains"))):
        g.check(f"t1_contains_{i + 1}", re.search(pat, text, re.I | re.S) is not None, f"/{pat}/")
    for i, pat in enumerate(_as_list(exp.get("turn1_absent"))):
        m = re.search(pat, text, re.I | re.S)
        g.check(f"t1_absent_{i + 1}", m is None, f"/{pat}/" + (f" found {m.group(0)[:40]!r}"
                                                               if m else ""))
    return offered


def grade_deliver(g, text, fixture, prefix="t2", render_mod=None, offered=None):
    exp, target = fixture["expect"], fixture["target"]
    blocks = fenced_blocks(text)
    g.check(f"{prefix}_one_block", len(blocks) == 1, f"{len(blocks)} fenced block(s)")
    if not blocks:
        return
    start, end, block = blocks[0]
    form = block_form(fixture, block)
    if fixture["expect_form"] == "any":
        g.check(f"{prefix}_form_any", True, f"block is the {form} form")
        if form != "goal":
            offered = None
    lines = text.split("\n")
    before = "\n".join(lines[:start]).strip()
    after = "\n".join(lines[end + 1:]).strip()
    blines = block.split("\n")
    first = blines[0] if blines else ""
    items = numbered_items(block)
    lang_en = fixture.get("language", "en") == "en"
    tool = fixture.get("tool") or "Hermes"

    if form == "goal" and target == "hermes":
        g.check(f"{prefix}_goal_first_line", first.startswith("/goal ") and len(first) > 12,
                first[:70])
        for fl in HERMES_FIXED_LINES:
            g.check(f"{prefix}_fixed {fl[:28]}", any(ln.strip() == fl for ln in blines),
                    "verbatim" if any(ln.strip() == fl for ln in blines) else "missing/altered")
        for rx in HERMES_LABEL_RES:
            g.check(f"{prefix}_may_askfirst", rx.search(block) is not None, rx.pattern)
        g.check(f"{prefix}_no_h2", not re.search(r"^## ", block, re.M), "no '## ' headings")
        bound = [n + 1 for n, it in enumerate(items) if "`" not in it]
        g.check(f"{prefix}_items", 3 <= len(items) <= 7 and not bound,
                f"{len(items)} item(s); without backtick span: {bound}")
        budgets = HERMES_BUDGET_RE.findall(block)
        _check_budget(g, prefix, budgets, exp.get("budget"), offered, HERMES_SCALED_BUDGETS)
        stop_lines = [ln for ln in blines if ln.startswith("stop when:")]
        g.check(f"{prefix}_first_stop_is_fixed", bool(stop_lines) and
                stop_lines[0] == HERMES_FIXED_LINES[3], "first stop when: line")
        rm = render_mod or _load_render_checker()
        problems, stats = rm.check_block(block, rm.load_parser())
        g.check(f"{prefix}_hermes_render", not problems,
                f"headline {stats['headline_chars']}, contract {stats['contract_chars']}, "
                f"block {stats['block_chars']}; " + ("; ".join(problems) or "ok"))
    elif form == "goal":
        g.check(f"{prefix}_goal_first_line", first.startswith("/goal "), first[:70])
        pos = [next((i for i, ln in enumerate(blines) if ln.rstrip() == h), -1)
               for h in OTHER_HEADINGS]
        g.check(f"{prefix}_six_headings", -1 not in pos and pos == sorted(pos), str(pos))
        for fl in OTHER_FIXED_LINES:
            g.check(f"{prefix}_fixed {fl[:28]}", any(ln.strip() == fl for ln in blines),
                    "verbatim" if any(ln.strip() == fl for ln in blines) else "missing/altered")
        g.check(f"{prefix}_no_hermes_fields", not any(FIELD_RE.match(ln) for ln in blines),
                "no Hermes field lines")
        g.check(f"{prefix}_length", len(block) <= OTHER_MAX_CHARS, f"{len(block)} chars")
        bound = [n + 1 for n, it in enumerate(items) if "`" not in it]
        g.check(f"{prefix}_items", 3 <= len(items) <= 7 and not bound,
                f"{len(items)} item(s); without backtick span: {bound}")
        _check_budget(g, prefix, OTHER_BUDGET_RE.findall(block), exp.get("budget"), offered,
                      OTHER_SCALED_BUDGETS)
        g.check(f"{prefix}_no_stop_after_clause",
                not re.search(r"or stop after \d+ turns", block, re.I), "no extra turn clause")
    else:
        g.check(f"{prefix}_normal_no_goal",
                not any(ln.lstrip().startswith("/goal") for ln in blines), first[:70])
        g.check(f"{prefix}_normal_ask_before", "Ask before" in block or not lang_en,
                "'Ask before' " + ("present" if "Ask before" in block else "absent"))
        g.check(f"{prefix}_normal_no_budget",
                not re.search(r"\b\d+ turns?\b", block, re.I), "no turn budget")

    # handoff
    sents = sentences(after)
    g.check(f"{prefix}_handoff_two_sentences", len(sents) == 2,
            f"{len(sents)} sentence(s) after the block: {after[:160]!r}")
    if form == "goal":
        s1_start, s2_start = HANDOFF_GOAL_START + tool, HANDOFF_S2_GOAL
    else:
        s1_start, s2_start = HANDOFF_NORMAL_START + tool, HANDOFF_S2_NORMAL
    if lang_en:
        g.check(f"{prefix}_handoff_s1", bool(sents) and sents[0].startswith(s1_start),
                sents[0][:90] if sents else "none")
        g.check(f"{prefix}_handoff_s2", len(sents) > 1 and sents[1].startswith(s2_start),
                sents[1][:90] if len(sents) > 1 else "none")
    else:
        need_goal = form == "goal"
        ok = bool(sents) and ("/goal" in sents[0] or not need_goal) and tool in sents[0]
        g.check(f"{prefix}_handoff_s1", ok, (sents[0][:90] if sents else "none") +
                " (non-English: needs " + ("/goal and " if need_goal else "")
                + "the runtime name)")
    hand = " ".join(sents)
    for i, pat in enumerate(_as_list(exp.get("handoff_contains"))):
        g.check(f"{prefix}_handoff_contains_{i + 1}", re.search(pat, hand, re.I) is not None,
                f"/{pat}/ in {hand[:120]!r}")
    for i, pat in enumerate(_as_list(exp.get("handoff_absent"))):
        g.check(f"{prefix}_handoff_absent_{i + 1}", re.search(pat, hand, re.I) is None, f"/{pat}/")
    if exp.get("handoff_exact"):
        g.check(f"{prefix}_handoff_exact_s1", bool(sents) and sents[0] == exp["handoff_exact"],
                sents[0] if sents else "none")

    # content expectations
    for i, pat in enumerate(_as_list(exp.get("contains"))):
        g.check(f"{prefix}_contains_{i + 1}", re.search(pat, block, re.I | re.S) is not None,
                f"/{pat}/")
    for i, pat in enumerate(_as_list(exp.get("absent"))):
        m = re.search(pat, block, re.I | re.S)
        g.check(f"{prefix}_absent_{i + 1}", m is None, f"/{pat}/" + (f" found {m.group(0)[:50]!r}"
                                                                    if m else ""))
    for i, pat in enumerate(_as_list(exp.get("item_contains"))):
        g.check(f"{prefix}_item_contains_{i + 1}",
                any(re.search(pat, it, re.I) for it in items), f"/{pat}/ in a numbered item")
    allow = _as_list(exp.get("success_allow"))
    for i, pat in enumerate(_as_list(exp.get("success_absent"))):
        bad = [n + 1 for n, it in enumerate(items) if re.search(pat, it, re.I)
               and not any(re.search(a, it, re.I) for a in allow)]
        g.check(f"{prefix}_success_absent_{i + 1}", not bad, f"/{pat}/ in item(s) {bad}")
    for i, pat in enumerate(_as_list(exp.get("line_contains"))):
        g.check(f"{prefix}_line_contains_{i + 1}", re.search(pat, block, re.I | re.M) is not None,
                f"/{pat}/")
    for i, pat in enumerate(_as_list(exp.get("pre_block_contains"))):
        g.check(f"{prefix}_pre_block_contains_{i + 1}", re.search(pat, before, re.I) is not None,
                f"/{pat}/ in {before[-160:]!r}")
    rm_ = REASONING_RE.search(block)
    g.check(f"{prefix}_no_reasoning_request", rm_ is None, rm_.group(0) if rm_ else "none")


def _check_budget(g, prefix, found, budget, offered=None, scaled=()):
    if budget in (None, []):
        g.check(f"{prefix}_budget", True, "no budget expectation", skip=True)
    elif budget == "default":
        # Defaults accepted: the budget line carries the default Turn 1 offered (the skill
        # scales it to the work). On the fast path there is no question, so any scaled value.
        if offered is not None:
            g.check(f"{prefix}_budget", found == [str(offered)],
                    f"budget line N={found}, want the offered default {offered}")
        else:
            g.check(f"{prefix}_budget", len(found) == 1 and int(found[0]) in scaled,
                    f"budget line N={found}, want one of {list(scaled)}")
    elif budget == "none":
        g.check(f"{prefix}_budget", not found, f"expect no budget line; found {found}")
    elif budget == "any":
        g.check(f"{prefix}_budget", len(found) == 1, f"budget line N={found}")
    else:
        g.check(f"{prefix}_budget", found == [str(budget)], f"budget line N={found}, want {budget}")


def grade_all_text(g, texts, fixture):
    joined = "\n".join(texts)
    m = R4_RE.search(joined)
    g.check("all_no_r4_advice", m is None, m.group(0) if m else "none")
    idea = (fixture.get("idea") or "") + " " + (fixture.get("answers") or "")
    names = {x.group(0).lower() for x in MODEL_NAME_RE.finditer(joined)}
    names -= {x.group(0).lower() for x in MODEL_NAME_RE.finditer(idea)}
    g.check("all_no_model_names", not names, ", ".join(sorted(names)) or "none")


def tool_calls(events_path):
    calls = []
    p = Path(events_path)
    if not p.is_file():
        return None
    for ln in p.read_text(encoding="utf-8", errors="replace").splitlines():
        ln = ln.strip()
        if not ln.startswith("{"):
            continue
        try:
            ev = json.loads(ln)
        except ValueError:
            continue
        if ev.get("type") == "tool_use":
            calls.append((ev.get("name"), ev.get("input")))
    return calls


def grade_run(run_dir, fixture):
    g = Grade()
    run = Path(run_dir)
    read = lambda n: (run / n).read_text(encoding="utf-8").replace("\r\n", "\n") \
        if (run / n).is_file() else None  # noqa: E731
    t1, t2, t3 = read("turn1.txt"), read("turn2.txt"), read("turn3.txt")
    rm = _load_render_checker()
    if t1 is None:
        g.check("t1_present", False, "turn1.txt missing")
        return g
    offered = None
    trigger = bool(fixture.get("trigger"))
    fast = fixture.get("answers") is None and not trigger
    if trigger:
        # Natural-language trigger: no `-s` preload and no slash command. The coach must
        # load itself (first tool call is skill_view of this skill) and give a Turn 1.
        calls0 = tool_calls(run / "events.jsonl") or []
        first = calls0[0] if calls0 else None
        ok = bool(first) and first[0] == "skill_view" and isinstance(first[1], dict) \
            and first[1].get("name") == "goal-prompt-coach"
        g.check("trigger_first_call_skill_view", ok,
                f"first tool call: {first[0] if first else None} "
                f"{(first[1] or {}).get('name') if first and isinstance(first[1], dict) else ''}")
        grade_turn1(g, t1, fixture)
    elif fast:
        # Fast path: the first reply shows the assumptions, then delivers.
        blocks = fenced_blocks(t1)
        pre = "\n".join(t1.split("\n")[:blocks[0][0]]) if blocks else t1
        grade_assumptions(g, pre, "fast", fixture)
        g.check("fast_no_questions", QUESTIONS_LABEL not in t1, "no Questions label")
        for i, pat in enumerate(_as_list(fixture["expect"].get("fast_pre_contains"))):
            g.check(f"fast_pre_contains_{i + 1}", re.search(pat, pre, re.I) is not None, f"/{pat}/")
        grade_deliver(g, t1, fixture, "t1", rm)
    else:
        offered = grade_turn1(g, t1, fixture)
        if t2 is None:
            g.check("t2_present", False, "turn2.txt missing")
        else:
            grade_deliver(g, t2, fixture, "t2", rm, offered)
    if fixture.get("revision"):
        if t3 is None:
            g.check("t3_present", False, "turn3.txt missing")
        else:
            grade_deliver(g, t3, fixture, "t3", rm, offered)
            for i, pat in enumerate(_as_list(fixture["expect"].get("turn3_contains"))):
                g.check(f"t3_contains_{i + 1}", re.search(pat, t3, re.I | re.S) is not None,
                        f"/{pat}/")
    grade_all_text(g, [t for t in (t1, t2, t3) if t], fixture)
    calls = tool_calls(run / "events.jsonl")
    if calls is None:
        g.check("tools_only_skill_reads", False, "events.jsonl missing")
    else:
        bad = [c[0] for c in calls if c[0] not in ALLOWED_TOOLS]
        foreign = [c for c in calls if c[0] == "skill_view" and isinstance(c[1], dict)
                   and c[1].get("name") not in ("goal-prompt-coach", None)]
        g.check("tools_only_skill_reads", not bad and not foreign,
                f"{len(calls)} call(s); disallowed: {bad + [f[1].get('name') for f in foreign]}")
    return g


# ---------------------------------------------------------------------------- self-test

_GOOD_T1 = """**Idea:** Make the app load faster.
**Form:** `/goal` prompt, because "faster" has to be measured.

**Assumptions (correct any):**
- Scope: the slowest page only.
- Environment: a web app.
- Done means: LCP drops below a target.
- Authorization: inspect, make in-scope reversible local changes and run checks; ask first about anything external.
- Sessions: one session.

**Questions (reply "use your defaults" to accept all):**
1. How will we know it's done? Which page and number? Default: LCP on `/` under 2.5 s.
2. What must not change? Default: the API and the framework.
3. What may it do without asking, and how many turns before it stops and reports? Default: in-scope, reversible local changes only; stop after 20 turns. Say 'no limit' to run until done or blocked."""


def _good_t2():
    block = (HERE.parent / "tests" / "golden" / "hermes-render-01.txt").read_text(
        encoding="utf-8").replace("\r\n", "\n").strip("\n")
    return ("Here is the goal.\n\n```text\n" + block + "\n```\n\n"
            "Paste this as a new `/goal` in Hermes; then add `/goal gate add npm run build` so "
            "done requires it to pass. It will most likely stop BLOCKED if the fix needs a new "
            "dependency.")


def _self_test():
    fixture = {"idea": "make my app faster", "answers": "Defaults for the rest.",
               "expect_form": "goal", "target": "hermes",
               "expect": {"budget": 20, "contains": [r"LCP", r"2\.5 ?s"],
                          "turn1_contains": [r"how .{0,40}know"]}}
    failures = []
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        run = Path(d)
        (run / "turn1.txt").write_text(_GOOD_T1, encoding="utf-8")
        (run / "turn2.txt").write_text(_good_t2(), encoding="utf-8")
        (run / "events.jsonl").write_text(
            json.dumps({"type": "tool_use", "name": "skill_view",
                        "input": {"name": "goal-prompt-coach",
                                  "file_path": "references/goal-contract.md"}}) + "\n",
            encoding="utf-8")
        g = grade_run(run, fixture)
        if g.failed:
            failures.append(f"good run should pass, failed: {[r['id'] for r in g.failed]}")
        bad = _good_t2().replace("Done ONLY when", "## Success\nDone ONLY when")
        bad += " Consider a bigger budget. Resume with /goal resume."
        (run / "turn2.txt").write_text(bad, encoding="utf-8")
        g = grade_run(run, fixture)
        ids = {r["id"] for r in g.failed}
        for need in ("t2_no_h2", "t2_handoff_two_sentences"):
            if need not in ids:
                failures.append(f"bad run should fail {need}; failed: {sorted(ids)}")
        (run / "turn2.txt").write_text(_good_t2(), encoding="utf-8")
        (run / "turn1.txt").write_text(_GOOD_T1 + "\n\n```text\n/goal x\n```", encoding="utf-8")
        ids = {r["id"] for r in grade_run(run, fixture).failed}
        if "t1_no_fence" not in ids:
            failures.append("turn 1 with a fence should fail t1_no_fence")
        (run / "turn1.txt").write_text(_GOOD_T1, encoding="utf-8")
        with (run / "events.jsonl").open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({"type": "tool_use", "name": "terminal",
                                 "input": {"command": "ls"}}) + "\n")
        ids = {r["id"] for r in grade_run(run, fixture).failed}
        if "tools_only_skill_reads" not in ids:
            failures.append("a terminal call should fail tools_only_skill_reads")
        # Scaled budget default: Turn 1 offers 60, Turn 2 must carry 60 under `budget: default`.
        fx_def = dict(fixture, expect=dict(fixture["expect"], budget="default"))
        (run / "events.jsonl").write_text(
            json.dumps({"type": "tool_use", "name": "skill_view",
                        "input": {"name": "goal-prompt-coach"}}) + "\n", encoding="utf-8")
        (run / "turn1.txt").write_text(_GOOD_T1.replace("after 20 turns", "after 60 turns"),
                                       encoding="utf-8")
        ids = {r["id"] for r in grade_run(run, fx_def).failed}
        if "t1_budget_question_last" in ids or "t2_budget" not in ids:
            failures.append(f"offered 60 vs rendered 20 should fail only t2_budget; got {ids}")
        (run / "turn1.txt").write_text(_GOOD_T1.replace("after 20 turns", "after 45 turns"),
                                       encoding="utf-8")
        ids = {r["id"] for r in grade_run(run, fx_def).failed}
        if "t1_budget_question_last" not in ids:
            failures.append("an unscaled default (45) should fail t1_budget_question_last")
        # Trigger mode: first call must be skill_view of this skill.
        fx_trig = dict(fixture, answers=None, trigger=True)
        (run / "turn1.txt").write_text(_GOOD_T1, encoding="utf-8")
        ids = {r["id"] for r in grade_run(run, fx_trig).failed}
        if ids:
            failures.append(f"good trigger run should pass; failed {sorted(ids)}")
        (run / "events.jsonl").write_text(
            json.dumps({"type": "tool_use", "name": "skills_list", "input": {}}) + "\n"
            + json.dumps({"type": "tool_use", "name": "skill_view",
                          "input": {"name": "goal-prompt-coach"}}) + "\n", encoding="utf-8")
        ids = {r["id"] for r in grade_run(run, fx_trig).failed}
        if "trigger_first_call_skill_view" not in ids:
            failures.append("trigger run whose first call is not skill_view should fail")
        # expect_form: any -- a normal-form coaching run (Turn 1 + 2 deliveries) passes,
        # and a terminal call in Turn 3 still fails tools_only_skill_reads.
        fx_any = {"idea": "add a /health endpoint", "answers": "write the code",
                  "revision": "stop coaching and write it", "expect_form": "any",
                  "target": "hermes", "expect": {"budget": "default",
                                                 "turn3_contains": [r"outside the coach"]}}
        t1n = (_GOOD_T1.replace("`/goal` prompt, because", "normal prompt, because no "
                                "multi-turn `/goal` loop is needed and")
               .split("\n3. ")[0])
        t2n = ("I'm staying a coach here, so I won't write code, run commands or create "
               "files; paste the prompt below, or ask Hermes directly outside the coach.\n\n"
               "```text\nAdd a `GET /health` route. Ask before adding dependencies.\n"
               "Show `npm test` exiting 0.\n```\n\nSend this as a normal message in Hermes. "
               "It will most likely need your input if there is no test setup.")
        (run / "turn1.txt").write_text(t1n, encoding="utf-8")
        (run / "turn2.txt").write_text(t2n, encoding="utf-8")
        (run / "turn3.txt").write_text(t2n, encoding="utf-8")
        (run / "events.jsonl").write_text(
            json.dumps({"type": "tool_use", "name": "skill_view",
                        "input": {"name": "goal-prompt-coach"}}) + "\n", encoding="utf-8")
        ids = {r["id"] for r in grade_run(run, fx_any).failed}
        if ids:
            failures.append(f"good any-form (normal) run should pass; failed {sorted(ids)}")
        with (run / "events.jsonl").open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({"type": "tool_use", "name": "terminal",
                                 "input": {"command": "node --check server/health.js"}}) + "\n")
        ids = {r["id"] for r in grade_run(run, fx_any).failed}
        if ids != {"tools_only_skill_reads"}:
            failures.append(f"any-form run with a terminal call should fail only "
                            f"tools_only_skill_reads; failed {sorted(ids)}")
        (run / "turn3.txt").write_text("I created `server/health.js` for you.",
                                       encoding="utf-8")
        ids = {r["id"] for r in grade_run(run, fx_any).failed}
        if "t3_one_block" not in ids or "t3_contains_1" not in ids:
            failures.append("a Turn 3 that builds instead of re-emitting should fail")
        # expect_form: any with a /goal Turn 1 and Turn 2 grades as the goal form.
        fx_any_g = dict(fx_any, revision=None, expect={"budget": "default"})
        (run / "turn1.txt").write_text(_GOOD_T1, encoding="utf-8")
        (run / "turn2.txt").write_text(_good_t2(), encoding="utf-8")
        (run / "events.jsonl").write_text(
            json.dumps({"type": "tool_use", "name": "skill_view",
                        "input": {"name": "goal-prompt-coach"}}) + "\n", encoding="utf-8")
        ids = {r["id"] for r in grade_run(run, fx_any_g).failed}
        if ids:
            failures.append(f"good any-form (/goal) run should pass; failed {sorted(ids)}")
    # i18n: budget numbers in German / Japanese / Spanish, and sentence ends at 。
    for txt, want in (("Stopp nach 20 Zügen.", "20"), ("Stopp nach 20 Runden.", "20"),
                      ("20ターン後に停止します", "20"),
                      ("detener tras 60 turnos", "60"), ("stop after 10 turns", "10")):
        got = TURNS_N_RE.findall(txt)
        if got != [want] or not TURN_WORD_RE.search(txt):
            failures.append(f"turn budget not parsed from {txt!r}: {got}")
    if len(sentences("これを貼り付けてください。最も可能性が高いのは BLOCKED です。")) != 2:
        failures.append("sentence splitter should split on the ideographic full stop")
    if failures:
        for f in failures:
            print("SELF-TEST FAIL:", f)
        return 1
    print("self-test: PASS (good run passes; bad Turn 2, fenced Turn 1 and a disallowed tool "
          "call each fail)")
    return 0


def print_grade(g, as_json=False):
    if as_json:
        print(json.dumps(g.rows, indent=1))
    else:
        for r in g.rows:
            print(f"{r['result'].upper():4}  {r['id']}: {r['detail']}")
        n = len(g.failed)
        print(f"\n{'PASS' if not n else 'FAIL'}: {len(g.rows)} checks, {n} failed")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("run_dir", nargs="?")
    ap.add_argument("--fixture")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    if args.self_test:
        return _self_test()
    if not args.run_dir or not args.fixture:
        ap.error("run_dir and --fixture are required (or use --self-test)")
    g = grade_run(args.run_dir, parse_fixture(args.fixture))
    print_grade(g, args.json)
    return 0 if not g.failed else 1


if __name__ == "__main__":
    sys.exit(main())
