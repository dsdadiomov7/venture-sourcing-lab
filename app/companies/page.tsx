import { SiteHeader } from "@/components/site-header";
import { ArrowUpRight } from "lucide-react";
import { profiles, displayDate, roundAmount } from "@/lib/company-profiles";

export const metadata = { title: "Company profiles · Venture Sourcing Lab" };

export default function Companies() {
  return <main className="min-h-screen bg-background text-foreground">
    <SiteHeader active="profiles" />
    <div className="mx-auto max-w-6xl px-5 py-12 sm:px-8">
      <p className="text-xs font-bold uppercase tracking-[.18em] text-[#175bc7]">September pilot</p>
      <h1 className="mt-3 text-3xl font-semibold tracking-tight sm:text-4xl">Company profiles</h1>
      <p className="mt-5 max-w-2xl text-lg leading-8 text-[#53627f]">I researched three companies from the pilot to see what I could verify about their founders, investors and funding rounds. These profiles are examples from that study.</p>
      <div className="my-8 flex flex-wrap gap-x-8 gap-y-3 border-y border-[#dce3ef] py-5 text-sm"><span><strong>{profiles.length} profiles</strong> researched</span><span><strong>45 pilot companies</strong> without detailed profiles</span><span>Checked {displayDate(profiles[0].checkedDate)}</span></div>
      <div className="grid gap-5 md:grid-cols-3">{profiles.map(p=><a key={p.slug} href={`/companies/${p.slug}`} className="group flex flex-col rounded-2xl border border-[#d7dfeb] bg-white p-6 transition hover:border-[#175bc7] hover:shadow-lg focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-[#175bc7]">
        <span className="text-xs font-bold uppercase tracking-wider text-[#64728c]">{p.sector}</span>
        <h2 className="mt-4 text-2xl font-semibold tracking-tight">{p.name}</h2>
        <p className="mt-3 min-h-20 text-sm leading-6 text-[#53627f]">{p.description}</p>
        <div className="mt-6 border-t border-[#e1e7f0] pt-5"><p className="text-xs text-[#64728c]">Featured funding announcement</p><p className="mt-1 font-semibold">{roundAmount(p.featuredRound.amountUsd)} · {p.featuredRound.label}</p><p className="mt-1 text-xs text-[#64728c]">{displayDate(p.featuredRound.announcedDate)}</p></div>
        <p className="mt-5 text-sm text-[#53627f]">{p.founders.length} founders · {p.investors.length} named investors</p><span className="mt-6 flex items-center justify-between font-semibold text-[#175bc7]">View profile <ArrowUpRight size={19} /></span>
      </a>)}</div>
      <aside className="mt-8 rounded-xl border border-[#dce3ef] bg-[#eaf0f9] p-5 text-sm leading-6 text-[#405173]"><strong>What the sources establish.</strong> A financing announcement tells me who participated in a past round. I’d still need to confirm whether the company is raising today and who currently owns shares. <a className="underline" href="/">View the weekly shortlist</a>.</aside>
    </div>
  </main>;
}
