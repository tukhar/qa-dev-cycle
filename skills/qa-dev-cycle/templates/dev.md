# Developer agent prompt (fill the <angle> parts)

Spawn with `subagent_type: "qa-dev-cycle:developer"`. The agent's role, rules and report format
come from the plugin's `agents/developer.md`; this prompt carries only the run's context. If that
agent type is not available, spawn a general-purpose agent and put the body of
`agents/developer.md` above this prompt.

PROJECT: <project>.

Where fixes go: <the working tree of <repo> on branch <branch>, uncommitted>.

Files you own: <file list>.

Context: <what the component does, contracts, product rules, how docs are generated, e.g. built
from <build script>>.

Test command: <test command>.

Tickets:
<paste the triaged tickets with triage notes>
