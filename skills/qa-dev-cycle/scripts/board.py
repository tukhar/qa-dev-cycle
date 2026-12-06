# -*- coding: utf-8 -*-
"""Render the virtual Jira board (tickets.json -> site/index.html)."""
import collections
import html
import json
import os

D = os.path.dirname(os.path.abspath(__file__))
STATE = json.load(open(os.path.join(D, "tickets.json")))

# status -> (column label, column key)
COLS = [
    ("open", "Open", "QA filed it; waiting for triage"),
    ("triaged", "Triaged", "Judged valid; queued for a developer"),
    ("in-fix", "In fix", "A developer agent is working on it"),
    ("ready-for-qa", "Ready for QA", "Fixed; back with the reporting QA agent"),
    ("reopened", "Reopened", "QA rejected the fix or the triage call"),
    ("needs-decision", "Needs your decision", "Product call only you can make"),
    ("done", "Done", "QA verified the fix, or accepted it as invalid"),
]
SEV_ORDER = {"blocker": 0, "major": 1, "minor": 2, "trivial": 3}


def e(s):
    return html.escape(str(s if s is not None else ""), quote=True)


def card(t):
    hist = "".join(
        f"<li><b>R{h.get('round', '?')} · {e(h['actor'])}</b> → {e(h['status'])}: {e(h.get('note', ''))}</li>"
        for h in t.get("history", []))
    res = t.get("resolution") or ""
    return f"""<article class="card sev-{e(t.get('severity', 'minor'))}" id="{e(t['key'])}">
 <p class="top"><span class="key">{e(t['key'])}</span><span class="sev">{e(t.get('severity', ''))}</span>
  <span class="chk">{e(t.get('check', ''))}</span></p>
 <h3>{e(t['title'])}</h3>
 <p class="who">Reporter {e(t.get('reporter', ''))}{(' · assignee ' + e(t['assignee'])) if t.get('assignee') else ''} · {e(t.get('type', ''))}</p>
 {f'<p class="res">{e(res)}</p>' if res else ''}
 <details><summary>Details and history</summary>
  <p><b>Summary.</b> {e(t.get('summary', ''))}</p>
  <p><b>Expected.</b> {e(t.get('expected', ''))}</p><p><b>Actual.</b> {e(t.get('actual', ''))}</p>
  <p><b>Evidence.</b> {e(t.get('evidence', ''))}</p>
  {f"<p><b>Triage.</b> {e(t['triage'])}</p>" if t.get('triage') else ''}
  {f"<p><b>Fix.</b> {e(t['fix'])}</p>" if t.get('fix') else ''}
  <ol class="hist">{hist}</ol>
 </details>
</article>"""


def main():
    tickets = STATE.get("tickets", [])
    by = collections.defaultdict(list)
    for t in tickets:
        by[t["status"]].append(t)
    for v in by.values():
        v.sort(key=lambda t: (SEV_ORDER.get(t.get("severity"), 9), t["key"]))
    counts = {k: len(by[k]) for k, _, _ in COLS}
    sev = collections.Counter(t.get("severity") for t in tickets)
    open_blockers = sum(1 for t in tickets if t.get("severity") == "blocker" and t["status"] != "done")
    cols = "".join(
        f'<section class="col"><h2>{lab} <span>{counts[k]}</span></h2><p class="hint">{hint}</p>'
        + ("".join(card(t) for t in by[k]) or '<p class="empty">Nothing here</p>') + "</section>"
        for k, lab, hint in COLS)
    log = "".join(f"<li><b>{e(x['when'])}</b> {e(x['text'])}</li>" for x in reversed(STATE.get("log", [])))
    kp = [(str(len(tickets)), "tickets filed"), (str(counts["done"]), "done"),
          (str(open_blockers), "open blockers"), (f"{STATE.get('round', 0)} of 5", "round")]
    kpis = "".join(f'<div class="kpi"><b>{a}</b><span>{b}</span></div>' for a, b in kp)
    page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Virtual Jira</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Spectral:wght@500&family=JetBrains+Mono:wght@500&display=swap" rel="stylesheet">
<style>
/* VOICE: a release triage board — terse, factual, every ticket traceable
   IDEA: a Jira board pinned to the wall during release week
   PICTURE: the board itself, columns left to right in the order tickets move
   COLOUR and TYPE: white, ink, ultramarine for progress, carmine for blockers; Spectral titles, Inter text
   LAYOUT: status strip, then horizontally scrolling columns that stack on phones */
:root{{color-scheme:light dark;--bg:light-dark(#fff,#0d0e18);--ink:light-dark(#14110f,#e9e7f2);--soft:light-dark(#4b4f5c,#a9adbf);
--line:light-dark(#d9dbe3,#2a2d40);--panel:light-dark(#f4f5f8,#161829);--card:light-dark(#fff,#1b1d30);
--acc:light-dark(#1d2bd8,#8f9bff);--bad:light-dark(#b3171f,#ff8a8f);--warn:light-dark(#9a5b00,#f2b35b)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 Inter,system-ui,sans-serif;overflow-x:clip}}
header{{padding:clamp(24px,4vw,44px) max(4vw,16px) 12px}}
h1{{font:500 clamp(28px,3.6vw,42px)/1.08 Spectral,Georgia,serif;margin:0 0 8px;text-wrap:balance;max-width:28ch}}
.sub{{color:var(--soft);max-width:80ch;margin:0}}
.kpis{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin-top:18px;max-width:900px}}
.kpi{{background:var(--panel);border-radius:10px;padding:10px 14px}}.kpi b{{display:block;font:500 28px/1.1 Spectral,Georgia,serif}}
.kpi span{{color:var(--soft);font-size:13px}}
.board{{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(290px,1fr);gap:14px;overflow-x:auto;padding:16px max(4vw,16px) 28px;scroll-snap-type:x proximity}}
.col{{background:var(--panel);border-radius:12px;padding:12px;scroll-snap-align:start}}
.col h2{{font-size:15px;margin:0;display:flex;justify-content:space-between}}.col h2 span{{color:var(--soft)}}
.hint{{color:var(--soft);font-size:12.5px;margin:2px 0 10px}}.empty{{color:var(--soft);font-size:13px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 12px;margin-bottom:10px}}
.card.sev-blocker{{border-color:var(--bad)}}
.top{{display:flex;gap:8px;align-items:center;margin:0;font-size:12.5px;flex-wrap:wrap}}
.key{{font:500 12.5px "JetBrains Mono",monospace}}.sev{{font-weight:600;text-transform:none}}
.sev-blocker .sev{{color:var(--bad)}}.sev-major .sev{{color:var(--warn)}}.sev-minor .sev,.sev-trivial .sev{{color:var(--soft)}}
.chk{{color:var(--acc)}}
.card h3{{font-size:14.5px;margin:6px 0 4px;line-height:1.35}}
.who{{color:var(--soft);font-size:12.5px;margin:0}}.res{{font-size:13px;margin:6px 0 0;background:var(--panel);border-radius:6px;padding:6px 8px}}
details{{margin-top:6px;font-size:13px}}summary{{cursor:pointer;color:var(--acc);min-height:28px}}
details p{{margin:6px 0}}.hist{{padding-left:18px;margin:6px 0}}.hist li{{margin-bottom:4px}}
.log{{padding:0 max(4vw,16px) 40px;max-width:1000px}}.log h2{{font:500 22px Spectral,Georgia,serif}}.log li{{margin-bottom:6px}}
@media(max-width:700px){{.board{{grid-auto-flow:row;grid-auto-columns:auto}}.kpis{{grid-template-columns:repeat(2,minmax(0,1fr))}}}}
</style></head><body>
<header><p class="sub">{e(STATE.get('project', ''))} · simulated QA cycle · updated {e(STATE.get('updated', ''))}</p>
<h1>{e(STATE.get('headline', 'Virtual Jira'))}</h1>
<p class="sub">{e(STATE.get('lede', ''))}</p>
<div class="kpis">{kpis}</div></header>
<main class="board" aria-label="Ticket board">{cols}</main>
<section class="log"><h2>Cycle log</h2><ul>{log}</ul></section>
</body></html>"""
    os.makedirs(os.path.join(D, "site"), exist_ok=True)
    open(os.path.join(D, "site", "index.html"), "w").write(page)
    print("tickets", len(tickets), dict(counts), dict(sev))


if __name__ == "__main__":
    main()
