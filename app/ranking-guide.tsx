"use client";

import { useState } from "react";
import { BarChart3, Check, FileSearch, ListOrdered, SlidersHorizontal } from "lucide-react";
import thesis from "@/research/config/investment_thesis.json";

const tabs = ["Live search", "Research score", "Measuring quality"] as const;
const steps = [
  { icon: FileSearch, name: "Collect evidence", detail: "Start with funding announcements and SEC Form D filings. Some filings give very little detail about the business." },
  { icon: SlidersHorizontal, name: "Match your criteria", detail: "Each word in your theme must match the available search text. The filters narrow the results further." },
  { icon: ListOrdered, name: "Order the matches", detail: "Sort by date or company name. If dates match, the company name breaks the tie." },
];

export function RankingGuide({ sort, hasSearched, query, matchCount, shownCount }: {
  sort: string; hasSearched: boolean; query: string; matchCount: number; shownCount: number;
}) {
  const [tab, setTab] = useState<(typeof tabs)[number]>("Live search");
  const [terms, setTerms] = useState(["benefits navigation", "employee benefits"]);
  const [stage, setStage] = useState("series a");
  const [truePositives, setTruePositives] = useState(6);
  const [falsePositives, setFalsePositives] = useState(4);
  const weights: Record<string, number> = { ...thesis.positive_keywords, ...thesis.negative_keywords };
  const stagePoints = thesis.preferred_stages.includes(stage) ? thesis.stage_fit_weight : 0;
  const score = terms.reduce((sum, term) => sum + weights[term], 0) + stagePoints;
  const label = score >= thesis.high_threshold ? "High" : score >= thesis.medium_threshold ? "Medium" : "Low";
  const falseNegatives = 8 - truePositives;
  const trueNegatives = 12 - falsePositives;
  const precision = truePositives + falsePositives ? truePositives / (truePositives + falsePositives) : 0;
  const recall = truePositives / 8;
  const f1 = precision + recall ? 2 * precision * recall / (precision + recall) : 0;
  function toggle(term: string) { setTerms(previous => previous.includes(term) ? previous.filter(t => t !== term) : [...previous, term]); }

  return <section id="ranking-guide" aria-labelledby="ranking-guide-title" className="mt-9 scroll-mt-6 overflow-hidden rounded-2xl border border-border bg-white">
    <div className="flex flex-wrap items-center justify-between gap-4 border-b border-border p-5 sm:p-7">
      <div><p className="mb-2 text-sm font-semibold text-primary">Inside the search</p><h2 id="ranking-guide-title" className="text-2xl font-semibold tracking-tight">How funding search works</h2><p className="mt-2 max-w-2xl text-base leading-6 text-muted-foreground">Search covers a wider set of companies than the weekly shortlist. I use it to check a source or look for companies the ranking missed.</p></div>
      <BarChart3 aria-hidden="true" className="text-primary" size={30} />
    </div>
    <div className="flex flex-wrap gap-2 border-b border-border bg-[#f8faff] p-4 sm:px-7" role="group" aria-label="Explanation view">
      {tabs.map(name => <button type="button" key={name} aria-pressed={tab === name} aria-controls="ranking-explanation" onClick={() => setTab(name)} className={`rounded-lg border px-4 py-2.5 text-sm font-semibold transition ${tab === name ? "border-primary bg-primary text-white" : "border-border bg-white text-muted-foreground hover:bg-secondary"}`}>{name}</button>)}
    </div>
    <div id="ranking-explanation" className="p-5 sm:p-7">
      {tab === "Live search" && <div>
        <p className="mb-5 inline-flex rounded-full bg-secondary px-3 py-1.5 text-sm font-semibold text-secondary-foreground">Search by theme and filter the results</p>
        <ol className="grid gap-4 lg:grid-cols-3">{steps.map((step, index) => <li key={step.name} className="relative rounded-xl border border-border p-5"><div className="mb-5 flex items-center justify-between"><span className="font-mono text-sm text-muted-foreground">0{index + 1}</span><step.icon size={23} className="text-primary" aria-hidden="true" /></div><h3 className="text-base font-semibold">{step.name}</h3><p className="mt-2 text-base leading-6 text-muted-foreground">{step.detail}</p></li>)}</ol>
        <div className="mt-5 grid gap-5 rounded-xl bg-[#101b35] p-5 text-white sm:grid-cols-[1fr_auto]">
          <div><h3 className="font-semibold">{hasSearched ? "Your current search" : "Ready when you search"}</h3><p className="mt-2 break-words text-base leading-6 text-slate-200">{hasSearched ? `${query ? `Matching “${query}”. ` : "All themes. "}Showing ${shownCount} of ${matchCount} matching signals. Ordered by ${sort === "name" ? "company name" : "newest announcement / filing"}.` : "Enter a theme and select your filters above. Company results appear only after you search."}</p></div><span className="self-center rounded-lg border border-slate-600 px-3 py-2 text-sm">Sorted by date or name</span>
        </div>
        <div className="mt-5 grid gap-5 text-base leading-6 text-muted-foreground sm:grid-cols-2"><p><strong className="text-foreground">Try a broader search.</strong> A company with an unknown stage drops out when you select a stage. A short filing can also miss a theme. Remove a filter or try another phrase.</p><p><strong className="text-foreground">Check the financing.</strong> I use a Form D to verify what the company reported selling. I still look for the original announcement to confirm the round size and date.</p></div>
      </div>}
      {tab === "Research score" && <div>
        <p className="mb-4 inline-flex rounded-full bg-amber-50 px-3 py-1.5 text-sm font-semibold text-amber-900">Keyword scoring example</p>
        <p className="max-w-3xl text-base leading-7 text-muted-foreground">I started with keywords because I could trace each point to a specific phrase. This early example gives extra points for a preferred stage. In the weekly comparison I set that bonus to zero and checked the financing separately. Changing this example leaves your search and the weekly list unchanged.</p>
        <div className="mt-6 grid gap-6 lg:grid-cols-[1.35fr_1fr]">
          <div><h3 className="text-base font-semibold">Try the scoring rules</h3><p className="mt-1 text-sm text-muted-foreground">Illustration only. Select terms as if they appeared in a source record.</p><div className="mt-4 flex flex-wrap gap-2">{Object.entries(weights).map(([term, weight]) => <button type="button" key={term} aria-pressed={terms.includes(term)} onClick={() => toggle(term)} className={`flex items-center gap-2 rounded-lg border px-3 py-2 text-left text-sm ${terms.includes(term) ? "border-primary bg-secondary text-secondary-foreground" : "border-border text-muted-foreground"}`}>{terms.includes(term) && <Check size={14} aria-hidden="true" />}<span>{term}</span><strong>{weight > 0 ? "+" : ""}{weight}</strong></button>)}</div><label className="search-label mt-5">Disclosed stage<select className="search-control" value={stage} onChange={e => setStage(e.target.value)}>{[...thesis.preferred_stages, "series d", "unknown"].map(value => <option key={value} value={value}>{value === "unknown" ? "Unknown / not disclosed" : value.replace(/\b\w/g, c => c.toUpperCase())}</option>)}</select></label><p className="mt-3 text-sm leading-6 text-muted-foreground">This saved draft ({thesis.version}) gives +{thesis.stage_fit_weight} for pre-seed through Series C. Your Series B-or-earlier focus is narrower; a revised research configuration needs evaluation before replacing it.</p></div>
          <div className="rounded-xl border border-border bg-[#f8faff] p-5"><div className="flex items-end justify-between gap-3"><div><p className="text-sm font-semibold text-muted-foreground">Illustrative baseline score</p><p className="mt-2 text-5xl font-semibold tracking-tight" aria-live="polite">{score}<span className="ml-2 text-base font-normal text-muted-foreground">points</span></p></div><span className="rounded-lg bg-white px-3 py-2 text-sm font-semibold">{label} relevance</span></div><div className="mt-6 space-y-3">{[...terms.map(term => ({ name: term, value: weights[term] })), { name: "Preferred stage", value: stagePoints }].map(item => <div key={item.name}><div className="mb-1 flex justify-between gap-3 text-sm"><span>{item.name}</span><strong>{item.value > 0 ? "+" : ""}{item.value}</strong></div><div className="h-2 overflow-hidden rounded-full bg-slate-200"><div className={`h-full rounded-full ${item.value < 0 ? "bg-amber-600" : "bg-primary"}`} style={{ width: `${Math.abs(item.value) / 5 * 100}%` }} /></div></div>)}</div><div className="mt-6 grid grid-cols-3 gap-2 border-t border-border pt-4 text-center text-sm"><div><strong className="block">Low</strong>&lt; {thesis.medium_threshold}</div><div><strong className="block">Medium</strong>{thesis.medium_threshold} to &lt; {thesis.high_threshold}</div><div><strong className="block">High</strong>≥ {thesis.high_threshold}</div></div><p className="mt-4 text-sm leading-6 text-muted-foreground">No evidence is not the same as a poor company. Missing descriptions can lower this baseline’s score and should be reviewed.</p></div>
        </div>
      </div>}
      {tab === "Measuring quality" && <div>
        <p className="mb-4 inline-flex rounded-full bg-secondary px-3 py-1.5 text-sm font-semibold text-secondary-foreground">Practice with 20 example records</p>
        <p className="max-w-3xl text-base leading-7 text-muted-foreground">Suppose I rated 8 of 20 companies worth exploring. Move the sliders to see how many good leads a model finds and how many extra companies I have to read through.</p>
        <div className="mt-6 grid gap-6 lg:grid-cols-2">
          <div><label className="search-label">Relevant records correctly selected: {truePositives} / 8<input type="range" className="w-full accent-[#245eea]" min="0" max="8" value={truePositives} onChange={e => setTruePositives(Number(e.target.value))} /></label><label className="search-label mt-5">Irrelevant records incorrectly selected: {falsePositives} / 12<input type="range" className="w-full accent-[#b45309]" min="0" max="12" value={falsePositives} onChange={e => setFalsePositives(Number(e.target.value))} /></label><table className="mt-6 w-full border-separate border-spacing-1 text-center text-sm"><caption className="mb-2 text-left font-semibold">Confusion matrix · Illustrative counts</caption><thead><tr><th scope="col" /><th scope="col" className="p-2">Actually relevant</th><th scope="col" className="p-2">Not relevant</th></tr></thead><tbody><tr><th scope="row" className="p-2 text-left">Selected</th><td className="rounded-lg bg-secondary p-4"><strong className="block text-2xl">{truePositives}</strong>True positives</td><td className="rounded-lg bg-amber-50 p-4"><strong className="block text-2xl">{falsePositives}</strong>False positives</td></tr><tr><th scope="row" className="p-2 text-left">Not selected</th><td className="rounded-lg bg-amber-50 p-4"><strong className="block text-2xl">{falseNegatives}</strong>False negatives</td><td className="rounded-lg bg-secondary p-4"><strong className="block text-2xl">{trueNegatives}</strong>True negatives</td></tr></tbody></table></div>
          <div className="space-y-3" aria-live="polite">{[
            { name: "Precision", value: precision, text: "Of the records selected, how many were relevant?", formula: `${truePositives} ÷ ${truePositives + falsePositives} selected` },
            { name: "Recall", value: recall, text: "Of all relevant records in the review set, how many did we find?", formula: `${truePositives} ÷ 8 relevant` },
            { name: "F1", value: f1, text: "A combined measure that rewards both precision and recall.", formula: "2 × precision × recall ÷ (precision + recall)" },
          ].map(metric => <div key={metric.name} className="rounded-xl border border-border p-4"><div className="flex items-center justify-between gap-3"><h3 className="font-semibold">{metric.name}</h3><strong className="text-2xl text-primary">{(metric.value * 100).toFixed(1)}%</strong></div><p className="mt-1 text-sm leading-6 text-muted-foreground">{metric.text}</p><p className="mt-1 text-sm text-muted-foreground">{metric.formula}</p><div className="mt-3 h-2 overflow-hidden rounded-full bg-secondary"><div className="h-full rounded-full bg-primary" style={{ width: `${metric.value * 100}%` }} /></div></div>)}<p className="text-sm leading-6 text-muted-foreground">When no records are selected, this example displays precision and F1 as 0, matching the evaluation code’s zero-division convention.</p></div>
        </div>
        <div className="mt-6 grid gap-4 sm:grid-cols-3">{[
          ["Precision@K", "Of the first K companies, what share did I rate Medium or High? Four in the first ten means 40% precision."],
          ["Recall@K", "Of all the relevant companies in a fully graded group, what share made the first K?"],
          ["NDCG@K", "How early did the strongest fits appear? I gave a High three times the weight of a Medium and a Low no weight."],
        ].map(([name, description]) => <div key={name} className="rounded-xl bg-[#f8faff] p-5"><h3 className="font-semibold">{name}</h3><p className="mt-2 text-sm leading-6 text-muted-foreground">{description}</p></div>)}</div>
        <div className="mt-6 border-t border-border pt-5"><h3 className="font-semibold">What I could measure each week</h3><p className="mt-2 text-base leading-7 text-muted-foreground">I graded every company on each shortlist, so I could compare precision at ten. Some companies further down the lists still have no grade. That leaves open how many good leads I missed.</p><p className="mt-2 text-base leading-7 text-muted-foreground">I was the only reviewer. The results tell me which rankings came closest to my judgment. <a className="text-primary underline" href="/weekly-review">See the model comparison</a>.</p></div>
      </div>}
    </div>
  </section>;
}
