# -*- coding: utf-8 -*-
"""Add a QA agent's tickets (JSON array file) to tickets.json as Open.

usage: ingest.py <reporter> <tickets-array.json>
"""
import json
import os
import sys

D = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(D, "tickets.json")


def main(reporter, path):
    state = json.load(open(P))
    new = json.load(open(path))
    seen = {t.get("qa_id") for t in state["tickets"]}
    added = 0
    for t in new:
        if t["id"] in seen:
            continue
        key = f"{state.get('key_prefix', 'VQA')}-{state['next_key']}"
        state["next_key"] += 1
        state["tickets"].append({
            "key": key, "qa_id": t["id"], "reporter": reporter, "title": t["title"],
            "check": t.get("check", ""), "type": t.get("type", ""), "severity": t.get("severity", "minor"),
            "summary": t.get("summary", ""), "steps": t.get("steps", ""), "expected": t.get("expected", ""),
            "actual": t.get("actual", ""), "evidence": t.get("evidence", ""),
            "suggested_fix": t.get("suggested_fix", ""), "status": "open",
            "history": [{"round": state["round"], "actor": reporter, "status": "open", "note": "filed"}],
        })
        added += 1
    json.dump(state, open(P, "w"), indent=1, ensure_ascii=False)
    print(reporter, "added", added, "total", len(state["tickets"]))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
