import { ArrowRight, ArrowUpRight, CalendarDays, ChevronDown } from "lucide-react";
import { studyList } from "@/lib/shortlist/rank";
import type { weeklyList } from "@/lib/shortlist/store";
import "./shortlist.css";

type LiveList = Awaited<ReturnType<typeof weeklyList>>;
type Lead = typeof studyList.companies[number];
const calendar = new Intl.DateTimeFormat("en-US", { timeZone: "UTC", month: "short", day: "numeric", year: "numeric" });
function date(day: string) { return calendar.format(new Date(day + "T12:00:00Z")); }

function Source({ url, label }: { url: string; label: string }) {
  return <a className="sl-source" href={url} target="_blank" rel="noopener noreferrer">{label}<ArrowUpRight size={15} aria-hidden="true" /></a>;
}

function FounderProfiles({ founders }: { founders: Lead["founders"] }) {
  return <div className="sl-founder-profiles">
    <h4>Founder LinkedIn</h4>
    {founders?.length ? <ul>{founders.map(founder => <li key={founder.linkedinUrl}>
      <a className="sl-source" href={founder.linkedinUrl} target="_blank" rel="noopener noreferrer">{founder.name}</a>
      <a href={founder.sourceUrl} aria-label={"Founder source for " + founder.name} target="_blank" rel="noopener noreferrer">Source</a>
    </li>)}</ul> : <p>No verified profile yet.</p>}
  </div>;
}

function RankedRow({ company: c, index }: { company: Lead; index: number }) {
  return <li className="sl-row">
    <span className="sl-index" aria-label={"Rank " + (index+1)}>{String(index+1).padStart(2,"0")}</span>
    <div className="sl-company">
      <div className="sl-company-head"><h3>{c.name}</h3><span>{c.stage}</span></div>
      <p className="sl-workflow">{c.workflow || c.product}</p>
      <div className="sl-actions">{c.website && <Source url={c.website} label="Company website" />}</div>
      <details className="sl-evidence"><summary>Evidence &amp; dates <ChevronDown size={15} aria-hidden="true" /></summary>
        <div><dl className="sl-facts"><dt>Buyer</dt><dd>{c.customer || "Unverified"}</dd><dt>Product</dt><dd>{c.product}</dd>
        {c.announcementDate ? <><dt>Announced</dt><dd>{date(c.announcementDate)}</dd><dt>Discovered</dt><dd>{date(c.discoveredOn ?? c.date)}</dd></> : <><dt>Study record</dt><dd>{date(c.date)}</dd></>}</dl>
        <div className="sl-source-list"><Source url={c.source} label="Feed source" />{c.announcementUrl && <Source url={c.announcementUrl} label="Issuer announcement" />}{c.customerStoryUrl && <Source url={c.customerStoryUrl} label={c.customerName+" customer story"} />}{c.evidenceUrl && c.evidenceUrl!==c.website && c.evidenceUrl!==c.customerStoryUrl && <Source url={c.evidenceUrl} label="Product evidence" />}</div>
        <FounderProfiles founders={c.founders} /></div>
      </details>
    </div><div className="sl-score"><span>TF-IDF score</span><b>{c.score.toFixed(2)}</b><small> / 3</small></div>
  </li>;
}

function Discoveries({ title, rows }: { title:string; rows: LiveList["earlier"] }) {
  if (!rows.length) return null;
  return <details className="sl-fold"><summary>{title}<span>{rows.length}</span><ChevronDown size={17} aria-hidden="true" /></summary>
    {rows.map(c=><article key={c.source}><h3><Source url={c.website} label={c.name}/></h3><p>{c.workflow}</p>
      {c.discoveredOn && <p className="sl-muted">Discovered {date(c.discoveredOn)}</p>}
      <div className="sl-source-list"><Source url={c.source} label="Feed source"/>{c.announcementDate && c.announcementUrl && <Source url={c.announcementUrl} label={"Announced "+date(c.announcementDate)} />}{c.customerStoryUrl && <Source url={c.customerStoryUrl} label={c.customerName+" customer story"}/>}</div>
    </article>)}
  </details>;
}

export function WeeklyShortlist({ live }: { live: LiveList | null }) {
  const current = live && (live.count || live.signalCount) ? live : null;
  const list = current ?? studyList;
  return <main className="sl-page">
    <header className="sl-banner"><div className="sl-banner-inner">
      <p className="sl-date"><CalendarDays size={16} aria-hidden="true"/>{date(list.start)} – {date(list.end)} UTC{!current && " · Saved study"}</p>
      <h1>Unum venture shortlist</h1>
      <p>This version uses the TF-IDF model I tested in November. The <a className="underline" href="https://venture-sourcing-lab.dsdadio.chatgpt.site/">hosted shortlist</a> shows TF-IDF alongside Qwen and uses a 100-point score to break Qwen ties.</p>
    </div></header>
    <div className="sl-layout"><section aria-labelledby="ranked-title" className="sl-ranked">
      {!current && <p className="sl-message">{live ? "No funding signals are available this week." : "The current feed is unavailable."} Showing the November study. {!live && <a href="/">Retry</a>}</p>}
      <div className="sl-panel-heading"><h2 id="ranked-title">Ranked companies</h2><span>{list.companies.length} of {list.count}</span></div>
      {list.count === 0 ? <p className="sl-message">No companies have a verified announcement and workflow for this week yet.</p> : <ol>{list.companies.map((c,i)=><RankedRow key={c.source} company={c} index={i}/>)}</ol>}
    </section><aside aria-label="Shortlist context" className="sl-rail">
      {current && <section className="sl-coverage"><h2>Week at a glance</h2><dl>
        <div><dt>Funding signals screened</dt><dd>{current.signalCount}</dd></div>
        <div><dt>Companies ranked</dt><dd>{current.count}</dd></div>
        <div><dt>Signals excluded after checks</dt><dd>{current.excludedSignals}</dd></div>
      </dl>{current.truncated && <p>Coverage includes the latest 1,500 signals.</p>}
      <a className="sl-search" href="/funding-search">Search funding signals <ArrowRight size={16} aria-hidden="true"/></a></section>}
      {current && <section className="sl-more" aria-label="Other discoveries"><Discoveries title="Earlier financings" rows={current.earlier}/><Discoveries title="Awaiting issuer date" rows={current.pending}/></section>}
      <details className="sl-fold sl-how"><summary>How ranking works<ChevronDown size={17} aria-hidden="true"/></summary>
        <p>The workflow-aware TF-IDF model scores each company’s buyer, product and workflow. The score weights a Medium prediction by one and a High prediction by three. Higher scores appear first.</p>
        <p>To enter this ranking, a company needs sourced evidence and an issuer announcement dated this week. An unspecified funding stage still needs verification.</p><a className="sl-source" href="/weekly-review">Compare the models <ArrowRight size={16} aria-hidden="true"/></a>
      </details>
    </aside></div>
  </main>;
}
