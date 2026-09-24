"""Portable HTML data-quality report; charts are derived only from the local manifest."""
from __future__ import annotations

import html
import json
from pathlib import Path

from .annotation import make_packet
from .pilot import load_pilot, summarize_pilot

def e(value) -> str:
    return html.escape(str(value))


def bar_chart(title: str, values: dict) -> str:
    maximum = max(values.values(), default=1) or 1
    rows = []
    for label, count in values.items():
        rows.append(f'<div class="barrow"><span>{e(label)}</span><div class="track"><div class="bar" style="width:{count / maximum * 100:.3f}%"></div></div><b>{count}</b></div>')
    return f'<section><h2>{e(title)}</h2>{"".join(rows)}</section>'


def monthly_chart(values: dict) -> str:
    pairs = list(values.items())
    max_count = max(values.values(), default=1) or 1
    points, labels = [], []
    for i, (month, count) in enumerate(pairs):
        x, y = 42 + i * 58, 175 - count / max_count * 125
        points.append(f"{x},{y:.2f}")
        labels.append(f'<circle cx="{x}" cy="{y:.2f}" r="4" fill="#167d8d"/><text x="{x}" y="{y-12:.2f}" text-anchor="middle">{count}</text><text x="{x}" y="202" text-anchor="middle">{e(month[-2:])}</text>')
    return '<section><h2>Publication months in the selected sample</h2><p class="muted">2025 month numbers. These are selection counts, not a funding-market trend.</p><svg role="img" aria-label="Monthly selected announcement counts" viewBox="0 0 720 215"><line x1="25" y1="175" x2="705" y2="175" stroke="#ccd9df"/><polyline fill="none" stroke="#167d8d" stroke-width="3" points="' + ' '.join(points) + '"/>' + ''.join(labels) + '</svg></section>'


def render_report(dataset: dict, stats: dict) -> str:
    facts = [("Announcements", stats["announcements"]), ("Companies", stats["companies"]),
             ("Round families", stats["round_families"]), ("Human labels", 0)]
    cards = ''.join(f'<div class="card"><strong>{n}</strong><span>{label}</span></div>' for label, n in facts)
    rows = []
    for r in dataset["records"]:
        amount = 'Undisclosed' if r["amount_millions"] is None else f'{r["amount_millions"]:g}M {r["currency"] or "currency unresolved"}'
        rows.append(f'<tr><td>{e(r["id"])}</td><td><a href="{e(r["source_url"])}" target="_blank" rel="noopener noreferrer">{e(r["company"])}</a><p>{e(r["summary"])}</p></td><td>{e(r["date"])}</td><td>{e(r["stage"])}</td><td>{e(amount)}<p>{e(r["amount_basis"])}</p></td><td>{e(r.get("notes", ""))}</td></tr>')
    css = 'body{font-family:system-ui,sans-serif;background:#f2f5f6;color:#17313d;margin:0}main{max-width:1180px;margin:auto;padding:36px}h1{font-size:34px;margin:8px 0}h2{font-size:21px}.muted,p{line-height:1.55}.muted{color:#526874}.banner{padding:18px;background:#fff1cf;border-left:4px solid #b17a08}.cards{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin:24px 0}.card,section{background:#fff;border:1px solid #dce4e8;border-radius:10px;padding:24px}.card strong{display:block;font-size:38px}.card span{color:#526874}.grid{display:grid;grid-template-columns:1fr 1fr;gap:18px}section{margin:18px 0}.grid section{margin:0}.barrow{display:grid;grid-template-columns:170px 1fr 28px;gap:10px;align-items:center;margin:16px 0;font-size:14px}.track{height:17px;background:#edf3f5;border-radius:3px}.bar{height:100%;background:#167d8d;border-radius:3px}svg{width:100%;font:14px system-ui;fill:#17313d}table{width:100%;border-collapse:collapse;font-size:13px}th,td{text-align:left;vertical-align:top;border-bottom:1px solid #dce4e8;padding:12px 8px}th{background:#e9f0f3}td p{font-size:12px;color:#526874;margin:6px 0}a{color:#075e8b}.scroll{overflow:auto}code{overflow-wrap:anywhere;font-size:12px}@media(max-width:760px){main{padding:18px}.cards{grid-template-columns:1fr 1fr}.grid{grid-template-columns:1fr}h1{font-size:28px}.barrow{grid-template-columns:145px 1fr 24px}section{padding:16px}}'
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Venture sourcing pilot analysis</title><style>{css}</style></head><body><main>
<p class="muted">VENTURE SOURCING LAB · DATA SCIENCE MILESTONE 0.2</p><h1>Real sources. Research still in progress.</h1><p class="muted">50 issuer announcements from 2025, reviewed through search on {e(dataset['source_accessed_date'])}.</p>
<div class="banner"><b>Metadata-only discovery and rubric-calibration pilot.</b> Facts are assistant-transcribed and await independent verification. Summaries are paraphrases, not original article text. This convenience sample cannot establish market prevalence, extraction accuracy or model performance.</div>
<div class="cards">{cards}</div><div class="grid">{bar_chart('Announcement mix by provisional sector', stats['sector_counts'])}{bar_chart('Stage as disclosed', stats['stage_counts'])}</div>
{monthly_chart(stats['publication_month_counts'])}
<div class="grid">{bar_chart('Source hosts', stats['source_host_counts'])}{bar_chart('Comparable disclosed USD round amounts', stats['amount_histogram'])}</div>
<section><h2>Amount statistics: explicit denominator</h2><p>Median: <b>${stats['median_comparable_usd_millions']:g} million</b> across <b>{stats['comparable_usd_rounds']}</b> latest round-family records. These are disclosed financing amounts, not uniformly equity-only valuations.</p><p>One latest announcement per round family. Exclude mixed debt/equity totals, lower bounds, incremental-only extensions, prior-year financing, undisclosed amounts and non-USD/unresolved currencies. No currency conversion. Do not sum repeated round announcements.</p><p class="muted">Excluded IDs: {e(', '.join(stats['excluded_from_amount_statistics']))}. Source amount notes remain in the table below.</p></section>
<section><h2>Data readiness and gaps</h2><ul><li>{stats['missing_amount']} announcements do not disclose an amount.</li><li>{stats['unknown_currency_with_amount']} disclosed amount has unresolved currency.</li><li>{stats['records_with_quality_notes']} records have explicit quality notes.</li><li>Epicore and Nest each have multiple announcements for one round family. These are updates, not identical articles.</li><li>No original full-text corpus, human ground truth or model metrics yet. Investors, headquarters, exact funding dates and extraction evidence still require systematic collection.</li><li>The pilot's company groups are reserved for development, not the final held-out test.</li></ul></section>
<section><h2>Independent reviewer files</h2><p><a href="reviewer_R1.html">Open reviewer R1</a> · <a href="reviewer_R2.html">Open reviewer R2</a></p><p>Each packet covers 48 company-round families with earlier related announcements linked. Give the files to different people. Both reviewers see original source links but no AI summaries, sector tags or model scores. Downloads preserve separate labels and evidence for agreement analysis.</p></section>
<section><h2>Source register and provisional records</h2><p class="muted">Descriptions below are assistant paraphrases. Sector categories are exploratory tags, not human relevance labels. A dollar code inferred from release context remains subject to source verification.</p><div class="scroll"><table><thead><tr><th>ID</th><th>Company and paraphrase</th><th>Publication date</th><th>Stage</th><th>Disclosed amount</th><th>Quality notes</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div></section>
<section><h2>Reproducibility</h2><p>Dataset: {e(dataset['dataset_id'])}. Source-manifest SHA-256:<br><code>{dataset['sha256']}</code></p><p>Run <code>PYTHONPATH=src python scripts/build_pilot.py</code> from the research directory. No network calls or API keys are needed to rebuild this report.</p><p>Source-specific permission for automated retrieval and full-text retention is not yet approved. This report contains factual metadata and short original paraphrases, not redistributed articles.</p></section></main></body></html>'''


def build_pilot(root: Path, destination: Path) -> dict:
    dataset = load_pilot(root / "data/pilot/announcements.json")
    stats = summarize_pilot(dataset)
    destination.mkdir(parents=True, exist_ok=True)
    template = (root / "templates/reviewer.html").read_text(encoding="utf-8")
    for reviewer in ("R1", "R2"):
        packet = make_packet(dataset, reviewer)
        payload = json.dumps(packet, ensure_ascii=False, indent=2)
        safe_payload = payload.replace("<", "\\u003c").replace("&", "\\u0026")
        (destination / f"reviewer_{reviewer}.html").write_text(template.replace("__PACKET_JSON__", safe_payload), encoding="utf-8")
        (destination / f"reviewer_{reviewer}.blank.json").write_text(payload, encoding="utf-8")
    (destination / "eda_summary.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    (destination / "pilot_report.html").write_text(render_report(dataset, stats), encoding="utf-8")
    return stats
