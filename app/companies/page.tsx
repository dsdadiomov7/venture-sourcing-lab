import Link from "next/link";
import { ArrowLeft, ArrowUpRight } from "lucide-react";
import { profiles, displayDate, roundAmount } from "@/lib/company-profiles";

export const metadata = { title: "Company profiles · Venture Sourcing Lab" };

export default function Companies() {
  return <main className="min-h-screen bg-[#f4f7fb] text-[#0b1739]">
    <header className="border-b border-[#dce3ef] bg-white"><div className="mx-auto flex max-w-6xl items-center justify-between gap-4 px-5 py-5 sm:px-8"><Link href="/" className="font-bold">Venture Sourcing Lab</Link><Link href="/" className="flex items-center gap-2 text-sm font-semibold text-[#175bc7]"><ArrowLeft size={16} /> New search brief</Link></div></header>
    <div className="mx-auto max-w-6xl px-5 py-12 sm:px-8">
      <p className="text-xs font-bold uppercase tracking-[.18em] text-[#175bc7]">Company intelligence</p>
      <h1 className="mt-3 text-4xl font-semibold tracking-tight sm:text-5xl">The people behind the raise.</h1>
      <p className="mt-5 max-w-2xl text-lg leading-8 text-[#53627f]">Explore founders, their backgrounds, and publicly disclosed investors—with the evidence one click away.</p>
      <div className="my-8 flex flex-wrap gap-x-8 gap-y-3 border-y border-[#dce3ef] py-5 text-sm"><span><strong>{profiles.length} profiles</strong> available</span><span><strong>45 pilot companies</strong> not yet researched for profiles</span><span>Checked {displayDate(profiles[0].checkedDate)}</span></div>
      <div className="grid gap-5 md:grid-cols-3">{profiles.map(p=><Link key={p.slug} href={`/companies/${p.slug}`} className="group flex flex-col rounded-2xl border border-[#d7dfeb] bg-white p-6 transition hover:border-[#175bc7] hover:shadow-lg focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-[#175bc7]">
        <span className="text-xs font-bold uppercase tracking-wider text-[#64728c]">{p.sector}</span>
        <h2 className="mt-4 text-2xl font-semibold tracking-tight">{p.name}</h2>
        <p className="mt-3 min-h-20 text-sm leading-6 text-[#53627f]">{p.description}</p>
        <div className="mt-6 border-t border-[#e1e7f0] pt-5"><p className="text-xs text-[#64728c]">Featured funding announcement</p><p className="mt-1 font-semibold">{roundAmount(p.featuredRound.amountUsd)} · {p.featuredRound.label}</p><p className="mt-1 text-xs text-[#64728c]">{displayDate(p.featuredRound.announcedDate)}</p></div>
        <p className="mt-5 text-sm text-[#53627f]">{p.founders.length} founders · {p.investors.length} named investors</p><span className="mt-6 flex items-center justify-between font-semibold text-[#175bc7]">View profile <ArrowUpRight size={19} /></span>
      </Link>)}</div>
      <aside className="mt-8 rounded-xl border border-[#dce3ef] bg-[#eaf0f9] p-5 text-sm leading-6 text-[#405173]"><strong>Public disclosure, with clear limits.</strong> These are initial research profiles, not ranked matches to your brief. Historical funding announcements do not establish that a company is raising today. Investor lists cover the sources reviewed and do not establish current ownership or a complete cap table.</aside>
    </div>
  </main>;
}
