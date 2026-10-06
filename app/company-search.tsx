"use client";

import { ChangeEvent, FormEvent, useEffect, useMemo, useRef, useState } from "react";
import Link from "next/link";
import { ArrowRight, ArrowUpRight, BookmarkPlus, CalendarDays, FileText, Search, UploadCloud, X } from "lucide-react";
import { Checkbox } from "@/components/ui/checkbox";
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { SearchCompany, EMPTY_FILTERS, filterError, fundingBasis, fundingLabel, SEARCH_SECTORS, SEARCH_STAGES, searchCompanies, SearchFilters } from "@/lib/company-search";
import { displayDate } from "@/lib/company-profiles";
import { SourcingForm } from "./sourcing-form";
import { SOURCE_NAMES } from "@/lib/funding-sources";
import { RankingGuide } from "./ranking-guide";

type SourceHealth = { id: string; last_attempt: string | null; last_success: string | null; last_error: string | null; saved_count: number; seen_count: number; status: string; pending_count: number };
type FundingData = { records: SearchCompany[]; sources: SourceHealth[]; truncated: boolean };
function checkedAt(value: string | null) { return value ? new Date(value).toLocaleString() : "Not checked yet"; }

function filterLabels(f: SearchFilters) {
  return [f.query && `Theme: ${f.query}`, ...f.sectors, ...f.stages, f.minAmount && `Min $${f.minAmount}M`, f.maxAmount && `Max $${f.maxAmount}M`, f.after && `From ${f.after}`, f.before && `Through ${f.before}`, f.founder && `Founder: ${f.founder}`, f.investor && `Investor: ${f.investor}`, f.exclude && `Exclude: ${f.exclude}`, f.profilesOnly && "With profiles"].filter(Boolean) as string[];
}

export function CompanySearch() {
  const [data, setData] = useState<FundingData>({ records: [], sources: [], truncated: false });
  const [loading, setLoading] = useState(true);
  const [dataError, setDataError] = useState("");
  const [refreshError, setRefreshError] = useState("");
  const [refreshing, setRefreshing] = useState(false);
  const [includePilot, setIncludePilot] = useState(false);
  async function loadData() {
    try {
      const response = await fetch("/api/funding", { cache: "no-store" });
      if (!response.ok) throw new Error("Funding data is temporarily unavailable. Please retry.");
      setData(await response.json()); setDataError("");
    } catch (e) { setDataError(e instanceof Error ? e.message : "Unable to load funding data."); }
    finally { setLoading(false); }
  }
  useEffect(() => { void loadData(); }, []);
  const collecting = refreshing || data.sources.some(source => source.status === "running");
  useEffect(() => {
    if (!collecting) return;
    const timer = setInterval(() => { void loadData(); }, 10000);
    return () => clearInterval(timer);
  }, [collecting]);
  async function refresh() {
    setRefreshing(true); setRefreshError("");
    try {
      for (let batch = 0; batch < 7; batch++) {
        const response = await fetch("/api/funding/refresh" + (batch ? "?source=sec" : ""), { method: "POST" });
        if (!response.headers.get("content-type")?.includes("application/json")) throw new Error("Collection was interrupted. Saved records are preserved; try refreshing again shortly.");
        const result = await response.json() as { error?: string; continueSec?: boolean; cleanupWarning?: string | null };
        if (!response.ok) throw new Error(result.error ?? (response.status === 409 ? "A refresh is already running." : "Refresh failed."));
        await loadData();
        if (result.cleanupWarning) setRefreshError(result.cleanupWarning);
        if (!result.continueSec) break;
      }
    } catch (e) { setRefreshError(e instanceof Error ? e.message : "Refresh failed."); }
    finally { setRefreshing(false); }
  }
  const dataset = useMemo(() => data.records.filter(c => includePilot || c.kind !== "pilot"), [data.records, includePilot]);
  const sectors = [...new Set([...SEARCH_SECTORS, ...dataset.map(c => c.sector)])].sort();
  const stages = [...new Set([...SEARCH_STAGES, ...dataset.map(c => c.stage)])];
  const [hasSearched, setHasSearched] = useState(false);
  const [briefOpen, setBriefOpen] = useState(false);
  const [thesisText, setThesisText] = useState("");
  const [thesisFile, setThesisFile] = useState<File | null>(null);
  const [uploadError, setUploadError] = useState("");
  const thesisInput = useRef<HTMLInputElement>(null);
  const [draft, setDraft] = useState<SearchFilters>(EMPTY_FILTERS);
  const [applied, setApplied] = useState<SearchFilters>(EMPTY_FILTERS);
  const [error, setError] = useState<string | null>(null);
  const [limit, setLimit] = useState(10);
  const [sort, setSort] = useState("newest");
  const labels = filterLabels(applied);
  const matches = useMemo(() => searchCompanies(applied, dataset).sort((a, b) => sort === "name" ? a.company.localeCompare(b.company) : b.date.localeCompare(a.date) || a.company.localeCompare(b.company)), [applied, sort, dataset]);
  const shown = matches.slice(0, limit);
  function setRecentWindow(days: number | null) {
    const end = new Date();
    const start = new Date(end);
    if (days) start.setUTCDate(start.getUTCDate() - days + 1);
    setDraft(previous => ({ ...previous, after: days ? start.toISOString().slice(0, 10) : "", before: days ? end.toISOString().slice(0, 10) : "" }));
  }
  function update<K extends keyof SearchFilters>(key: K, value: SearchFilters[K]) { setDraft(previous => ({ ...previous, [key]: value })); }
  function toggle(key: "sectors" | "stages", value: string) { update(key, draft[key].includes(value) ? draft[key].filter(item => item !== value) : [...draft[key], value]); }
  function submit(event: FormEvent) { event.preventDefault(); if (loading || dataError) return; const problem = filterError(draft); setError(problem); if (!problem) { setApplied({ ...draft }); setHasSearched(true); } }
  function selectThesis(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0] ?? null;
    if (file && (file.size > 10 * 1024 * 1024 || !/\.(pdf|docx|txt|csv|md)$/i.test(file.name))) {
      setUploadError("Choose a PDF, DOCX, TXT, CSV, or Markdown file up to 10 MB.");
      setThesisFile(null); event.target.value = ""; return;
    }
    setThesisFile(file); setUploadError("");
  }
  function reset() { setDraft(EMPTY_FILTERS); setApplied(EMPTY_FILTERS); setHasSearched(false); setError(null); setIncludePilot(false); }
  const sectorMap: Record<string, string> = { Healthcare: "HealthTech", "Insurance technology": "InsurTech", "Workforce software": "Future of work", "Employee benefits": "Future of work", "Enterprise software": "Enterprise software" };
  const briefFilters = hasSearched ? applied : draft;
  const brief = {
    thesis: `${thesisText.trim() ? thesisText.trim() + "\n\n" : ""}Search brief\n${filterLabels(briefFilters).length ? filterLabels(briefFilters).join("\n") : "No additional search filters"}\nRequested companies: ${limit}\nOrder: ${sort === "newest" ? "Newest announcement / filing" : "Company name"}`,
    sectors: briefFilters.sectors.length ? [...new Set(briefFilters.sectors.map(s => sectorMap[s] ?? "Other"))] : ["AI", "Enterprise software", "InsurTech", "HealthTech", "FinTech", "Future of work", "Data infrastructure", "Other"],
    stages: briefFilters.stages.length ? [...new Set(briefFilters.stages.map(s => s === "Seed extension" ? "Seed" : s === "Series E" ? "Growth" : s))] : ["Pre-seed", "Seed", "Series A", "Series B", "Series C", "Growth"],
    region: "Global / no restriction", mustHaveKeywords: briefFilters.query, exclusions: briefFilters.exclude,
    minRoundSize: briefFilters.minAmount ? `$${briefFilters.minAmount}M` : "", maxRoundSize: briefFilters.maxAmount ? `$${briefFilters.maxAmount}M` : "", companyCount: limit,
  };

  return <main className="mx-auto max-w-7xl px-5 pb-12 pt-8 sm:px-8 sm:pt-10">
    <div className="mb-8 flex flex-wrap items-end justify-between gap-5">
      <div><p className="mb-3 text-xs font-semibold uppercase tracking-[.18em] text-primary">Funding discovery</p><h1 className="text-3xl font-semibold tracking-[-.04em] sm:text-[2.75rem]">Find recently funded companies.</h1><p className="mt-3 text-muted-foreground">Discover companies working on the themes and capabilities you need.</p></div>
      <Dialog open={briefOpen} onOpenChange={setBriefOpen}><DialogTrigger asChild><button className="quiet-button border border-border bg-white"><BookmarkPlus size={16} /> Save sourcing brief</button></DialogTrigger><DialogContent className="max-h-[90vh] overflow-y-auto p-0 sm:max-w-3xl"><DialogHeader className="border-b border-border px-6 pb-5 pt-7 sm:px-8"><DialogTitle className="text-xl">Save your sourcing brief</DialogTitle><DialogDescription>Your thesis, document, and search criteria are included below. Add your details to save the research request. Automatic document-based matching is not connected yet.</DialogDescription></DialogHeader><SourcingForm initialCriteria={brief} initialFile={thesisFile} /></DialogContent></Dialog>
    </div>

    <div className="mb-5 flex flex-wrap items-center justify-between gap-3 rounded-xl border border-border bg-secondary/50 px-4 py-3 text-sm"><p><strong>How results are ordered:</strong> theme and criteria filters, then date or company name.</p><a href="#ranking-guide" className="font-semibold text-primary underline underline-offset-4">Explore ranking & evaluation</a></div>
    <section aria-label="Company search" className="rounded-2xl border border-border bg-white shadow-[0_8px_35px_rgba(16,27,53,0.035)]">
      <form onSubmit={submit} className="p-5 sm:p-7">
        <label htmlFor="company-query" className="mb-2 block text-sm font-semibold">Theme or capability</label>
        <div className="flex flex-col gap-3 sm:flex-row"><div className="relative flex-1"><Search className="pointer-events-none absolute left-4 top-1/2 -translate-y-1/2 text-muted-foreground" size={21} /><input id="company-query" type="search" value={draft.query} onChange={e => update("query", e.target.value)} placeholder="e.g. benefits navigation" aria-describedby="theme-search-help" className="h-14 w-full rounded-xl border border-border bg-[#f9fafc] pl-12 pr-4 text-base outline-none transition focus:border-primary focus:ring-2 focus:ring-primary/15" /></div><button className="primary-button h-14 sm:min-w-32" type="submit">Search <ArrowRight size={17} /></button></div>
        <p id="theme-search-help" className="mt-2 text-sm text-muted-foreground">Enter a focus area, problem, or capability. Search matches company descriptions and sectors.</p>
        <section aria-labelledby="thesis-heading" className="mt-6 rounded-xl border border-border bg-[#f8faff] p-5">
          <div className="mb-4"><h2 id="thesis-heading" className="text-base font-semibold">Start with your investment thesis</h2><p className="mt-1 text-sm text-muted-foreground">Upload your thesis or describe the companies you want to find.</p></div>
          <div className="grid gap-4 md:grid-cols-2">
            <div><button type="button" onClick={() => thesisInput.current?.click()} className="flex min-h-32 w-full items-center gap-4 rounded-xl border border-dashed border-[#9bb0cf] bg-white p-5 text-left transition hover:border-primary hover:bg-secondary/30"><UploadCloud size={26} className="shrink-0 text-primary" /><span className="min-w-0"><span className="block break-words text-sm font-semibold">{thesisFile ? thesisFile.name : "Upload a thesis document"}</span><span className="mt-2 block text-xs leading-5 text-muted-foreground">PDF, DOCX, TXT, CSV, or Markdown · Up to 10 MB</span></span></button><input aria-label="Thesis document" ref={thesisInput} type="file" className="sr-only" accept=".pdf,.docx,.txt,.csv,.md" onChange={selectThesis} />{thesisFile && <button type="button" className="quiet-button mt-1 !text-xs" onClick={() => { setThesisFile(null); if (thesisInput.current) thesisInput.current.value = ""; }}><X size={13} /> Remove document</button>}</div>
            <label className="search-label">Investment thesis or search description<textarea value={thesisText} onChange={e => setThesisText(e.target.value)} className="search-control min-h-24 resize-y" placeholder="e.g. Early-stage companies improving employee benefits or access to healthcare…" /></label>
          </div>
          {uploadError && <p role="alert" className="mt-3 text-sm text-destructive">{uploadError}</p>}
          <div className="mt-4 flex flex-wrap items-center justify-between gap-3"><p className="max-w-2xl text-xs leading-5 text-muted-foreground">Documents are saved with your sourcing request. Automatic thesis matching is not connected yet; use the theme search and filters for immediate results.</p><button type="button" className="quiet-button border border-border bg-white" onClick={() => setBriefOpen(true)}><FileText size={16} /> Continue with thesis</button></div>
        </section>
        <section aria-label="Funding source status" className="mt-5 rounded-xl border border-border p-4">
          <div className="flex flex-wrap items-center justify-between gap-3"><p className="text-sm font-medium">{loading ? "Loading funding data…" : `${data.records.filter(c => c.kind !== "pilot").length} stored funding signals`}</p><button type="button" disabled={refreshing || loading} onClick={refresh} className="quiet-button border border-border disabled:opacity-50">{refreshing ? "Collecting sources…" : "Refresh sources"}</button></div>
          <p className="mt-2 text-xs leading-5 text-muted-foreground">Public feed snapshots, with limited coverage. SEC notices describe securities offerings; they do not confirm an open raise. Detailed theme matching depends on the descriptions available.</p>
          {!loading && !data.sources.length && <p className="mt-2 text-xs text-muted-foreground">Initial collection has not completed.</p>}
          <ul className="mt-3 space-y-3 text-sm">{data.sources.filter(source => !source.id.endsWith("-indexed")).map(source => {
            const backup = data.sources.find(candidate => candidate.id === `${source.id}-indexed`);
            const usingBackup = source.status !== "complete" && source.status !== "running" && backup?.status === "complete";
            const active = usingBackup ? backup : source;
            return <li key={source.id}>
              <span className="font-medium">{SOURCE_NAMES[source.id] ?? source.id}</span>
              <span className="text-muted-foreground"> · Checked {checkedAt(active.last_attempt)} · {active.seen_count} items checked · {active.saved_count} new records</span>
              {source.status === "running" ? <p className="mt-1 text-muted-foreground">Collecting… Saved records remain searchable.</p>
                : usingBackup ? <><p className="mt-1 text-emerald-700">Google News coverage active</p><p className="mt-1 text-muted-foreground">Direct feed unavailable. Using indexed headlines and excerpts; coverage may be incomplete. {source.last_error}</p></>
                : source.last_error ? <p className="mt-1 text-amber-800">{source.last_error} Last complete check: {checkedAt(source.last_success)}.</p>
                : <span className={source.status === "complete" ? "text-emerald-700" : "text-muted-foreground"}> · {source.status === "complete" ? "Collection complete" : "Awaiting collection"}</span>}
              {backup?.last_error && !usingBackup && <p className="mt-1 text-amber-800">Google News coverage also unavailable: {backup.last_error}</p>}
            </li>;
          })}</ul>
          {refreshError && <p role="alert" className="mt-3 text-sm text-destructive">{refreshError} Stored records remain searchable.</p>}
          {data.truncated && <p className="mt-2 text-xs text-amber-800">Search covers the newest 1,500 stored records. Older records remain in storage.</p>}
          {dataError && <p role="alert" className="mt-3 text-sm text-destructive">{dataError} <button type="button" onClick={loadData} className="underline">Retry loading</button></p>}
          <label className="mt-4 flex items-center gap-2 text-xs"><Checkbox checked={includePilot} onCheckedChange={v => setIncludePilot(v === true)} /> Include historical 2025 pilot records</label>
        </section>
        <div className="mt-5 space-y-6 border-t border-border pt-5">
          <fieldset><legend className="mb-3 flex items-center gap-2 text-sm font-semibold"><CalendarDays size={16} className="text-primary" /> Announcement / filing window</legend><div className="flex flex-wrap gap-2">{[7, 30, 90].map(days => <button key={days} type="button" onClick={() => setRecentWindow(days)} className="quiet-button border border-border !text-sm">Last {days} days</button>)}<button type="button" onClick={() => setRecentWindow(null)} className="quiet-button border border-border !text-sm">All available dates</button><button type="button" onClick={() => update("stages", ["Seed", "Seed extension", "Series A"])} className="quiet-button border border-border !text-sm">Seed & Series A</button></div><p className="mt-2 text-xs text-muted-foreground">Presets fill the filters below. Select Search to apply. Early funding stage does not establish when a company was founded.</p></fieldset>
            <div className="grid gap-6 lg:grid-cols-2">{([{ key: "sectors", title: "Sectors", options: sectors }, { key: "stages", title: "Funding stages", options: stages }] as const).map(group => <fieldset key={group.key}><legend className="mb-3 text-sm font-semibold">{group.title} <span className="font-normal text-muted-foreground">· Any if empty</span></legend><div className="flex flex-wrap gap-2">{group.options.map(option => <label key={option} className={`flex cursor-pointer items-center gap-2 rounded-lg border px-3 py-2 text-sm transition ${draft[group.key].includes(option) ? "border-primary/35 bg-secondary text-secondary-foreground" : "border-border text-muted-foreground hover:bg-muted"}`}><Checkbox checked={draft[group.key].includes(option)} onCheckedChange={() => toggle(group.key, option)} />{option}</label>)}</div></fieldset>)}</div>
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4"><label className="search-label">Minimum round ($M)<input type="number" min="0" step="any" placeholder="No minimum" className="search-control" value={draft.minAmount} onChange={e => update("minAmount", e.target.value)} /></label><label className="search-label">Maximum round ($M)<input type="number" min="0" step="any" placeholder="No maximum" className="search-control" value={draft.maxAmount} onChange={e => update("maxAmount", e.target.value)} /></label><label className="search-label">Announced / filed from<input type="date" className="search-control" value={draft.after} onChange={e => update("after", e.target.value)} /></label><label className="search-label">Announced / filed through<input type="date" className="search-control" value={draft.before} onChange={e => update("before", e.target.value)} /></label></div>
            <p className="!mt-2 text-xs leading-5 text-muted-foreground">Round-size filters use disclosed USD round totals or components. SEC amounts sold, undisclosed amounts, lower bounds, mixed debt/equity, and other currencies are excluded.</p>
            <div className="grid gap-4 sm:grid-cols-3"><label className="search-label">Founder<input className="search-control" placeholder="e.g. Max Cohen" value={draft.founder} onChange={e => update("founder", e.target.value)} /></label><label className="search-label">Investor<input className="search-control" placeholder="e.g. General Catalyst" value={draft.investor} onChange={e => update("investor", e.target.value)} /></label><label className="search-label">Exclude keywords<input className="search-control" placeholder="Separate with commas" value={draft.exclude} onChange={e => update("exclude", e.target.value)} /></label></div>
            <div className="flex flex-wrap items-center justify-between gap-4"><div><label className="flex items-center gap-2 text-sm"><Checkbox checked={draft.profilesOnly} onCheckedChange={checked => update("profilesOnly", checked === true)} /> Only companies with researched profiles</label><p className="mt-2 text-xs text-muted-foreground">Founder and investor coverage currently spans 3 historical pilot companies; enable pilot records to include them.</p></div><div className="flex gap-2"><button type="button" onClick={reset} className="quiet-button">Reset all</button><button type="submit" className="primary-button">Search companies</button></div></div>
        </div>
        {error && <p role="alert" className="mt-4 text-sm text-destructive">{error}</p>}
      </form>
    </section>

    {hasSearched && <section aria-labelledby="results-title" className="mt-9">
      <div className="mb-5 flex flex-wrap items-center justify-between gap-4"><div aria-live="polite" aria-atomic="true"><h2 id="results-title" className="text-lg font-semibold">{matches.length} {matches.length === 1 ? "funding signal" : "funding signals"}{labels.length ? " found" : " to explore"}</h2><p className="mt-1 text-xs text-muted-foreground">Showing {shown.length} · Theme keywords matched to company descriptions and sectors</p></div><div className="flex flex-wrap gap-3"><label className="flex items-center gap-2 text-xs text-muted-foreground">Show<select className="search-control !w-auto !min-h-9 !py-1.5 text-sm" value={limit} onChange={e => setLimit(Number(e.target.value))}>{[5, 10, 25, 50, 100].map(n => <option key={n} value={n}>{n}</option>)}</select></label><label className="flex items-center gap-2 text-xs text-muted-foreground">Sort<select className="search-control !w-auto !min-h-9 !py-1.5 text-sm" value={sort} onChange={e => setSort(e.target.value)}><option value="newest">Newest announcement / filing</option><option value="name">Company name</option></select></label></div></div>
      {!!labels.length && <div className="mb-5 flex flex-wrap items-center gap-2">{labels.map((label, index) => <span key={`${label}-${index}`} className="max-w-full break-words rounded-md bg-secondary px-2.5 py-1.5 text-xs text-secondary-foreground">{label}</span>)}<button onClick={reset} className="quiet-button !min-h-8 !text-xs"><X size={13} /> Clear search</button></div>}
      <div className="overflow-hidden rounded-xl border border-border bg-white">{shown.length ? shown.map(company => <article key={company.id} className="grid gap-5 border-b border-border p-5 last:border-b-0 sm:p-6 lg:grid-cols-[1fr_180px] lg:gap-10">
        <div><div className="flex flex-wrap items-center gap-x-3 gap-y-2"><h3 className="text-lg font-semibold tracking-tight">{company.profile ? <Link className="hover:text-primary" href={`/companies/${company.profile.slug}`}>{company.company}</Link> : company.company}</h3><span className="rounded-md bg-muted px-2 py-1 text-[11px] font-medium text-muted-foreground">{company.stage}</span><span className="text-xs text-muted-foreground">{company.sector}</span><span className="text-xs font-medium text-primary">{company.kind === "sec_filing" ? "SEC notice" : company.kind === "pilot" ? "Historical pilot" : "Announcement candidate"}</span></div><p className="mt-2 max-w-3xl text-sm leading-6 text-muted-foreground">{company.summary}</p>{company.extractionNote && <p className="mt-2 text-xs leading-5 text-muted-foreground">{company.extractionNote}</p>}{company.firstSaleDate && <p className="mt-2 text-xs text-muted-foreground">First sale reported: {displayDate(company.firstSaleDate)}</p>}<div className="mt-4 flex flex-wrap items-center gap-x-5 gap-y-2 text-xs">{company.profile ? <Link href={`/companies/${company.profile.slug}`} className="inline-flex items-center gap-1 font-semibold text-primary">{company.profile.founders.length} founders · {company.profile.investors.length} disclosed investors <ArrowRight size={13} /></Link> : <span className="text-muted-foreground">Founder/investor profile not yet researched</span>}<a href={company.source_url} target="_blank" rel="noopener noreferrer" className="inline-flex items-center gap-1 text-muted-foreground hover:text-primary">{company.kind === "sec_filing" ? "SEC filing" : "Source announcement"} <ArrowUpRight size={13} /><span className="sr-only"> for {company.company}</span></a></div></div>
        <div className="flex items-center justify-between gap-3 border-t border-border pt-4 lg:block lg:border-l lg:border-t-0 lg:pl-6 lg:pt-0"><div><p className="text-xl font-semibold tracking-tight">{fundingLabel(company)}</p><p className="mt-1 text-xs text-muted-foreground">{fundingBasis(company)}</p></div><p className="text-sm font-medium text-foreground lg:mt-4"><span className="block text-xs font-normal text-muted-foreground">{company.kind === "sec_filing" ? "Filed" : "Announced"}</span>{displayDate(company.date)}</p></div>
      </article>) : <div className="px-6 py-16 text-center"><Search size={26} className="mx-auto mb-4 text-muted-foreground" /><h3 className="font-semibold">No stored funding signals match this search</h3><p className="mx-auto mt-2 max-w-md text-sm leading-6 text-muted-foreground">Try a broader theme or date range. Public feeds have limited coverage, and SEC filings often lack detailed business descriptions. No matches does not establish that no relevant companies exist.</p><button onClick={reset} className="quiet-button mt-4 text-primary">Clear search</button></div>}</div>
      <p className="mt-5 text-xs leading-6 text-muted-foreground">Automated funding candidates require review. The same business may appear under separate news and SEC identities. Historical funding does not establish that a company is raising today. Disclosed investors are a partial list, not a complete or current cap table.</p>
    </section>}
    <RankingGuide sort={sort} hasSearched={hasSearched} query={applied.query} matchCount={matches.length} shownCount={shown.length} />
  </main>;
}
