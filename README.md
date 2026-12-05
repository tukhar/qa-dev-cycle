# qa-dev-cycle

A [Claude Code](https://claude.com/claude-code) plugin that runs a simulated QA ↔ developer cycle on your work before real QA sees it.

Several QA subagents attack the change and file virtual Jira tickets. A triage agent judges each ticket. Developer agents fix the valid ones, and the QA agent who filed each ticket re-tests it and accepts or reopens. The loop repeats until nothing is open or a round cap is hit, and every ticket's history is tracked on a live board page.

## Install

In Claude Code:

```
/plugin install qa-dev-cycle --marketplace tukhar/qa-dev-cycle
```

On older Claude Code versions, add the marketplace first:

```
/plugin marketplace add tukhar/qa-dev-cycle
/plugin install qa-dev-cycle@qa-dev-cycle
```

Then ask Claude Code to "run a QA/dev cycle on <feature>" or "play QA against ourselves".

## Contents

- `.claude-plugin/plugin.json`: plugin manifest
- `.claude-plugin/marketplace.json`: marketplace manifest, so this repo can be added as a marketplace
- `agents/qa.md`, `agents/triage.md`, `agents/developer.md`: the QA, triage and developer subagents (role, rules, output format, allowed tools)
- `skills/qa-dev-cycle/SKILL.md`: the coordinator procedure and rules
- `skills/qa-dev-cycle/templates/`: per-run prompts for the QA, triage and developer agents, and the verify message
- `skills/qa-dev-cycle/scripts/ingest.py`: adds a QA agent's JSON tickets to `tickets.json`
- `skills/qa-dev-cycle/scripts/board.py`: renders `tickets.json` as a board page (`site/index.html`)

## Local development

```bash
claude --plugin-dir .
claude plugin validate .
```

## Guardrails

QA and triage agents have no file-editing tools (they can still run commands with Bash to test, and are told not to change the repo), developer agents never commit, only one developer writes a given file at a time, and paid or live calls stay within a budget you set.

## License

MIT
