# QA agent prompt (fill the <angle> parts)

Spawn with `subagent_type: "qa-dev-cycle:qa"`. The agent's role, rules and ticket format come
from the plugin's `agents/qa.md`; this prompt carries only the run's context. If that agent
type is not available, spawn a general-purpose agent and put the body of `agents/qa.md`
(two folders up from this skill, at the plugin root) above this prompt.

PROJECT / RELEASE: <project / release>. The team claims <the claim, e.g. "these N checks are
ready to ship">.

YOUR FOCUS (prefix your ticket ids "<ROLE>"): <slice: components, risks, questions to push on>.

WHAT QA WAS GIVEN: <repo path and branch; docs; configs; tests; saved outputs; rendered pages>.

FACTS YOU CAN RELY ON (not under test): <contracts, owned-by-others systems that cannot change,
product rules such as "prefer false negatives over false positives">.

ENVIRONMENT: <interpreter, env vars, test command, how to run live, credentials location>.
Live budget: at most <n> live runs. <Sandbox notes if live calls need it.>
Your scratch folder: <W>/qa/<role>/
