"use client";

import { useState } from "react";
import companies from "./review.json";

const methods = [{ key: "keyword", name: "Keyword rules" }, { key: "minilm", name: "MiniLM" }] as const;
type Order = "fit" | (typeof methods)[number]["key"];
const grades: Record<string, number> = { High: 3, Medium: 1, Low: 0 };

export function ReviewExplorer() {
  const [order, setOrder] = useState<Order>("fit");
  const [filter, setFilter] = useState("relevant");
  const shown = companies.filter(c => filter === "all" || c.fit !== "Low").sort((a, b) =>
    order === "fit" ? grades[b.fit] - grades[a.fit] || a.company.localeCompare(b.company) : a[order] - b[order]);
  return <>
    <div className="review-summary">{methods.map(method => {
      const top = companies.filter(c => c[method.key] <= 10);
      const relevant = top.filter(c => c.fit !== "Low").sort((a,b) => a[method.key] - b[method.key]);
      return <section key={method.key}><h2>{method.name}</h2><p><strong>{relevant.length} / {top.length}</strong> rated Medium or High</p>
        <small>{relevant.map(c => c.company).join(" and ")}</small></section>;
    })}</div>
    <section className="review-panel" aria-labelledby="company-heading">
      <div className="review-tools"><h2 id="company-heading">Reviewed companies</h2>
        <label>Show<select className="search-control" value={filter} onChange={e => setFilter(e.target.value)}>
          <option value="relevant">Medium and High fit</option><option value="all">All reviewed companies</option></select></label>
        <label>Order by<select className="search-control" value={order} onChange={e => setOrder(e.target.value as Order)}>
          <option value="fit">Analyst fit</option>{methods.map(m => <option value={m.key} key={m.key}>{m.name} rank</option>)}</select></label>
      </div>
      <p className="review-key" aria-live="polite">Showing {shown.length} of {companies.length} reviewed companies. Ranks are positions in the full pool of 30.</p>
      {shown.map(c => <article className="review-row" key={c.company}>
        <div><h3>{c.company} <span className={'fit-label fit-'+c.fit.toLowerCase()}>{c.fit} fit</span></h3>
          <p>{c.description}</p><div className="review-links"><a href={c.website} target="_blank" rel="noopener noreferrer">Company website</a>
          <a href={c.source} target="_blank" rel="noopener noreferrer">{c.source.includes("sec.gov/") ? "SEC filing" : "Funding announcement"}</a><span>Stage · {c.stage}</span></div></div>
        <dl>{methods.map(m => <div key={m.key}><dt>{m.name}</dt><dd>#{c[m.key]}</dd></div>)}</dl>
      </article>)}
    </section>
    <aside className="review-method"><h2>Reading the comparison</h2><p>Keyword rules matched terms in the company evidence. MiniLM used company descriptions to estimate fit. Both rankings were saved before the analyst saw the review. Twenty-eight companies shared the keyword score for positions 3–30, so a fixed tie-break set their displayed order. The 13 companies outside both top tens were unreviewed.</p></aside>
  </>;
}
