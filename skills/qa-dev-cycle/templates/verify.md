# Verify message (SendMessage to the original QA agent)

Round <n>. Developers responded to tickets you filed. Re-test each one yourself, using the same
rules as before (read-only repo, scratch folder, remaining live budget: <n>).

For a ticket marked fixed: run the fix's how_to_verify steps and your original steps; also look for
regressions next to the change. For a ticket triage called invalid or duplicate: read the rationale
and decide whether it holds.

Return ONE fenced ```json block, an array of:
{"key": "...", "decision": "accept|reopen|dispute", "evidence": "what you ran and saw",
 "note": "why, and what is still wrong if reopening"}
You may also file NEW tickets for regressions, in the original ticket format, in a second
```json block.

Tickets:
<paste the tickets with fix notes or triage rationale>
