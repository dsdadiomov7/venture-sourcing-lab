"use client";
import { useEffect, useState } from "react";
import type { studyList } from "@/lib/shortlist/rank";
type Discovery = Pick<typeof studyList.companies[number], "name" | "website" | "source" | "discoveredOn" | "announcementDate" | "announcementUrl" | "customerStoryUrl" | "customerName" | "workflow">;
type List = typeof studyList & { truncated?: boolean; signalCount?: number; excludedSignals?: number; earlier?: Discovery[]; pending?: Discovery[] };
function Discoveries({ title, rows }: {title:string; rows?: Discovery[]}) {
  if (!rows?.length) return null;
  return <details className="weekly-method"><summary>{title} ({rows.length})</summary>
    {rows.map(c=><article key={c.source} className="py-3"><h3><a href={c.website}>{c.name}</a></h3>
      <p>{c.announcementDate && c.announcementUrl ? <><a href={c.announcementUrl}>Announced {date(c.announcementDate)}</a> · </> : null}
        {c.discoveredOn && <>Discovered {date(c.discoveredOn)} · </>}<a href={c.source}>Feed source</a></p>
      <p>{c.workflow} {c.customerStoryUrl && <a href={c.customerStoryUrl}>{c.customerName} customer story</a>}</p></article>)}
  </details>;
}

function date(value: string) {
  return new Intl.DateTimeFormat("en-US", { timeZone: "UTC", month: "short", day: "numeric", year: "numeric" }).format(new Date(value + "T12:00:00Z"));
}
export function WeeklyShortlist({ example }: { example: List }) {
  const [live,setLive] = useState<List | null>(null);
  const [status,setStatus] = useState<"loading"|"ready"|"error">("loading");
  const [retry,setRetry] = useState(0);
  useEffect(() => {
    const controller = new AbortController();
    async function load() {
      try {
        const response = await fetch("/api/shortlist", { cache: "no-store", signal: controller.signal });
        if (!response.ok) throw Error();
        const result: List = await response.json();
        if (!controller.signal.aborted) { setLive(result); setStatus("ready"); }
      } catch { if (!controller.signal.aborted) setStatus("error"); }
    }
    void load(); return () => controller.abort();
  },[retry]);
  const current = live && (live.count > 0 || (live.signalCount ?? 0) > 0) ? live : null;
  const list = current ?? example;
  return <main className="weekly-list mx-auto max-w-6xl px-5 py-8 sm:px-8">
    <header><p className="weekly-period">{date(list.start)} – {date(list.end)}{!current && " · Saved study week"}</p>
      <h1>{current ? (current.count ? "This week’s top " + Math.min(current.count,10) + " for Unum" : "This week’s Unum shortlist") : "Weekly top 10 for Unum"}</h1>
      <p>Ranked by workflow-aware TF-IDF for insurance operations and employee benefits.</p></header>
    <div className="weekly-status" role="status">{status === "loading" ? "Checking the current funding feed. Showing the November study meanwhile." : status === "error" ? <>The current feed is unavailable. Showing the November study. <button onClick={() => { setStatus("loading"); setRetry(n=>n+1); }}>Retry</button></> : !current && live ? <>The feed has no rankable companies for {date(live.start)} – {date(live.end)}. Showing the November study.</> : null}
    </div>
    <section aria-label="Ranked companies"><div className="weekly-caption"><h2>Ranked companies</h2><span>{list.companies.length} of {list.count} companies ranked</span></div>
    {live && <p className="weekly-coverage">{live.signalCount} signals passed the initial discovery and stage checks. {live.count} companies have sourced workflows and a verified issuer announcement this week. {live.excludedSignals ? live.excludedSignals + " signals were excluded after checking the financing." : ""}</p>}
    {current?.truncated && <p>The feed returned its latest 1,500 signals. Earlier signals may be outside this ranking.</p>}
    {current && current.count === 0 && <p>No current-week issuer announcements have been verified for ranking yet.</p>}
    <ol>{list.companies.map((c,i)=><li key={c.source}>
      <span className="weekly-rank" aria-label={"Rank " + (i+1)}>{String(i+1).padStart(2,"0")}</span>
      <div className="weekly-company"><h3>{c.name}</h3><p className="weekly-meta">{c.stage} · {c.announcementDate ? <>Announced {date(c.announcementDate)} · Discovered {date(c.discoveredOn ?? c.date)}</> : date(c.date)}</p>
      <p>{c.product}</p>
      {c.customer && <p><strong>Buyer</strong> {c.customer}</p>}{c.workflow && <p><strong>Workflow</strong> {c.workflow}</p>}
      {(!c.customer || !c.workflow) && <p className="weekly-meta">Buyer or workflow needs verification in the source.</p>}
      <div className="weekly-links">{c.website ? <a href={c.website} target="_blank" rel="noopener noreferrer">Company website</a> : <span>Website unverified</span>}<a href={c.source} target="_blank" rel="noopener noreferrer">Feed source</a>{c.announcementUrl && <a href={c.announcementUrl} target="_blank" rel="noopener noreferrer">Issuer announcement</a>}{c.customerStoryUrl && <a href={c.customerStoryUrl} target="_blank" rel="noopener noreferrer">{c.customerName} customer story</a>}{c.evidenceUrl && c.evidenceUrl !== c.website && c.evidenceUrl !== c.customerStoryUrl && <a href={c.evidenceUrl} target="_blank" rel="noopener noreferrer">Product evidence</a>}</div></div>
      <span className="weekly-score">Model score <b>{c.score.toFixed(2)}</b> / 3</span></li>)}</ol></section>
    <Discoveries title="Earlier financings discovered this week" rows={live?.earlier} />
    <Discoveries title="Issuer announcement date still unverified" rows={live?.pending} />
    <details className="weekly-method"><summary>How the list is ranked</summary><p>The trained model ranks companies with a verified identity and sourced buyer, product and workflow descriptions. Other funding signals remain available in Search. A Medium prediction gets one point of weight and a High gets three. Higher scores appear first. Scores measure relative sourcing fit. Check the buyer and financing stage before following up.</p><a href="/weekly-review">See the research comparison</a></details>
  </main>;
}
