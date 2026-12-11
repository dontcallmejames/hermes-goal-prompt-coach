# Example: research with a fuzzy "done"

A research idea where "done" is fuzzy. The coach turns an open-ended task into a report with checkable sections, and makes every claim cite a source or say "unknown".

Captured live on Hermes Agent 2026.9.24 with Claude Opus 5.5; only line endings were normalized.

## User

```text
/goal-prompt-coach do a deep dive on my competitors
```

## Coach, Turn 1

> **Idea:** Research your main competitors in depth (who they are, what they sell, pricing, positioning, strengths and weaknesses, recent moves) and turn it into a written report you can act on.
> **Form:** `/goal` prompt, because "deep dive" is an open-ended research job over many sources and turns, and it needs a concrete deliverable to show when it's done.
>
> **Assumptions (correct any):**
> - Scope: In scope are your 3–5 most direct competitors and public sources only: their websites, pricing pages, docs, changelogs, reviews, job posts and news from the last 12 months. Out of scope are paid databases, signing up for trials, contacting anyone, and any analysis of your own internal data.
> - Environment: Hermes with web search, web extract and the browser. Output is a local Markdown report in a folder you choose.
> - Done means: One `competitors-report.md` with a profile of each competitor, a comparison table (pricing, key features, target customer, positioning), a SWOT for each, 3–5 opportunities for you, and a source URL for every factual claim.
> - Permissions: It may search and read public web pages and write local report files without asking. It asks first before creating accounts, starting trials, filling in forms, contacting a company, paying for any data source, or using your logged-in browser sessions.
> - Sessions: One session, with the report file serving as the progress record.
>
> **Questions (reply "use your defaults" to accept all):**
> 1. How will we know it's done? What should the finished report contain? Default: `competitors-report.md` covers every named competitor with all the sections above and a comparison table, every claim has a cited URL, and anything that couldn't be confirmed is marked "unverified".
> 2. What is your company or product, and which competitors should it cover (or should it find them)? Default: no default. I need your company or product name and a one-line description, plus any competitors you already know about. If you don't name any, it will find the top 5 itself and list them for you to approve before going deeper.
> 3. What may it do without asking, and how many turns before it stops and reports? Default: in-scope, reversible local changes only; stop after 20 turns. Say 'no limit' to run until done or blocked.

## User

```text
Competitors: Linear, Jira, Height. Inform our positioning vs them. Compare pricing, core features, target user, and one standout strength + weakness each. Markdown report. Cite sources, mark anything you can't verify as unknown. Defaults otherwise.
```

## Coach, Turn 2

> You didn't name your own product, so I framed positioning as openings in the market that you can measure your product against. Everything else uses the defaults, including the 20-turn budget.

```text
/goal Write a cited Markdown report comparing Linear, Jira and Height to inform our positioning.
`competitors-report.md` compares Linear, Jira and Height and ends with positioning openings, every factual claim cited or marked unknown.
Done ONLY when all checks pass and your final reply shows each result:
1. `competitors-report.md` has one section each for Linear, Jira and Height, with pricing tiers, per-user prices and date checked.
2. Each competitor section in `competitors-report.md` lists core features, target user, one standout strength and one standout weakness.
3. `competitors-report.md` has a comparison table: rows Linear, Jira, Height; columns pricing, core features, target user, strength, weakness.
4. Every factual claim in `competitors-report.md` cites a source URL or reads "unknown"; final reply states uncited-claim count: 0.
5. `competitors-report.md` ends with a "Positioning openings" section of 3–5 gaps, each tied to cited findings.
May: inspect local context; make in-scope, reversible changes; run checks; read public web pages. Ask first: external writes, destructive/irreversible actions, purchases/cost, material scope change, sign-ups or trials.
Method: Confirm each product is still sold before collecting its pricing.
Keep going until every check passes: diagnose and work through ordinary errors, timeouts and failing tools; don't end a turn with only a plan, a list of next steps, or an offer to continue.
verify: every numbered check above passes, and the final reply shows each check's command or file and its output; a check that never ran is not evidence; flag anything unverified.
constraints: Ask before using logged-in browser sessions; Ask before using paid data sources; Ask before contacting any company; Ask before adding or swapping competitors.
boundaries: public web via web search, web extract and browser; local file `competitors-report.md` in the working directory.
stop when: an authorization boundary, a real scope change, or input only the user can give is reached; report the obstacle, what you tried and the results, the unmet checks, and the smallest decision needed. A turn limit is not done.
stop when: also stop with that report if 20 turns pass before every check passes; it is not done.
```

> Paste this as a new `/goal` in Hermes. It will most likely stop BLOCKED if Height turns out to be discontinued and it needs you to decide whether to keep it or replace it with another competitor.
