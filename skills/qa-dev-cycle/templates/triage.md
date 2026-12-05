# Triage agent prompt (fill the <angle> parts)

Spawn with `subagent_type: "qa-dev-cycle:triage"`. The agent's role, verdict rules and output
format come from the plugin's `agents/triage.md`; this prompt carries only the run's context.
If that agent type is not available, spawn a general-purpose agent and put the body of
`agents/triage.md` above this prompt.

PROJECT / RELEASE: <project / release>.

Context: <repo path, branch, what is under test, facts and product rules, any owned-by-others
systems that cannot change>.

Tickets:
<paste the open tickets as JSON>
