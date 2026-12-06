---
name: qa-dev-cycle
description: Run a simulated QA/developer cycle on a feature before real QA sees it. Several QA subagents attack the work and file virtual Jira tickets, a triage agent judges them, developer agents fix the valid ones, and the original QA agent re-tests and accepts or reopens, round after round, with every ticket tracked on a live board page. Use when the user asks to pre-empt QA, self-review a release as QA would, "play QA against ourselves", or run a QA → dev → QA loop with agents.
---

# QA / dev cycle with subagents

You are the coordinator. You never test, judge or fix yourself; you brief agents,
move tickets, keep the board current and report. The user sees progress on the board.

## 0. Settle the inputs first (one AskUserQuestion, then don't ask again)

Fill what you can from the conversation; ask only what is missing:

1. **Under test**: the change, branch, handoff docs, tests, saved outputs, and facts the
   agents may take as given (contracts, owned-by-others systems that must not change).
2. **QA focus areas**: 3–5 non-overlapping slices (by component, by risk, plus one
   "follow the docs literally / integration" auditor). One QA agent per slice.
3. **Live budget**: how many paid or external calls (scans, API runs) in total, split per agent.
4. **Where fixes go**: working tree uncommitted (default), a separate worktree branch, or
   answers/patches only. Never commit or push unless the user says so.
5. **Tracker**: live board page (default) or a Markdown file in the repo.
6. **Round cap**: default 3; the user may choose more.

Create a work folder in your scratchpad, `<W>`, and copy this skill's `scripts/` into it.
Write `<W>/tickets.json`:

```json
{"project": "<name>", "key_prefix": "VQA", "round": 1, "updated": "", "headline": "", "lede": "",
 "next_key": 1, "tickets": [], "log": []}
```

Also write `<W>/agents.json` mapping role → agent id, focus and budget as you spawn them,
so the cycle survives a context compaction or a session restart.

## Agent types

The plugin defines three agents: `qa-dev-cycle:qa` and `qa-dev-cycle:triage` have no
file-editing tools (Read, Grep, Glob, Bash only), and `qa-dev-cycle:developer` can edit. Their
roles, rules and output formats live in the agent definitions, so the prompts from `templates/`
carry only the run's context. If those agent types are not available (the skill was installed on
its own, without the plugin), follow the fallback note at the top of each template.

## 1. QA round (parallel)

Spawn one QA agent (`qa-dev-cycle:qa`) per focus area in ONE message, with a prompt from `templates/qa.md`. Each gets its own
scratch folder `<W>/qa/<role>/`, read-only access to the repo and its share of the live budget.
Render and publish the board (`python3 <W>/scripts/board.py`, then publish
`<W>/site/index.html` as an artifact; reuse the same artifact on every later publish).

When a QA agent reports, save its JSON array to `<W>/qa/<role>/tickets.json` and run
`python3 <W>/scripts/ingest.py <role> <that file>`. Tickets enter as `open`.

## 2. Triage (one agent, all open tickets)

Spawn one triage agent (`qa-dev-cycle:triage`) with a prompt from `templates/triage.md` and every open ticket. For each it returns
`valid` (with severity and the file area the fix belongs to), `invalid`, `duplicate-of`, or
`needs-decision` (product calls only the user can make). Apply them to `tickets.json`:
valid → `triaged`; needs-decision → `needs-decision`; invalid/duplicate → send to the
reporter (step 4) before closing. Append a history entry for every change and republish.

## 3. Fix (developer agents, one writer per file area)

Group `triaged` tickets by file area. One developer agent (`qa-dev-cycle:developer`) per group, with a prompt from `templates/dev.md`;
run groups in parallel only when their files do not overlap, otherwise one after another.
Status → `in-fix`, then `ready-for-qa` with the agent's fix note. If the deliverable docs are
generated from a source (a build script), the developer edits the source and rebuilds.

## 4. Verify (the original QA agent)

Continue each reporting QA agent with SendMessage (its context stays intact) using
`templates/verify.md`: its `ready-for-qa` tickets with fix notes, plus any it filed that
triage called invalid or duplicate. Per ticket it answers `accept` → `done`, or
`reopen`/`dispute` with evidence → `reopened`. If a QA agent was stopped or is gone,
resume it with SendMessage first; spawn a fresh `qa-dev-cycle:qa` agent from `templates/qa.md` only if that fails,
and say so in the log.

## 5. Loop

Reopened tickets go back to triage (disputes) or straight to the same developer agent
(continue it with SendMessage). Increase `round`, republish. Stop when nothing is open,
triaged, in fix, ready for QA or reopened, or at the round cap.

## 6. Report

Republish the final board and tell the user: tickets filed, fixed and verified, still open
(with why), decisions only they can make, the files that changed (uncommitted), test results,
and how the plan or claims should change. Offer to commit only if the user asked for fixes
in the working tree.

## Rules that hold throughout

- Agents are briefed like peers: everything they need is in the prompt (they see nothing else).
- QA agents never edit the repo; developer agents never commit; nobody pushes.
- Two developer agents never write the same file at the same time.
- Live/paid calls stay inside the budget; each agent reports how many it used.
- Tickets never quote harmful or secret content; evidence is described neutrally.
- Every status change gets a history line `{round, actor, status, note}`; the board is the
  record the user reads, so republish after every phase.
- Background agents notify you on completion: never poll them, never predict their results.
