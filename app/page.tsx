import { ArrowUpRight, Database, FileSearch, ShieldCheck } from "lucide-react";
import { SourcingForm } from "./sourcing-form";
import Link from "next/link";

const workflow = [
  { number: "01", label: "Define the thesis", detail: "Tell us what a strong fit looks like." },
  { number: "02", label: "Set the search", detail: "Choose stages, markets, and result count." },
  { number: "03", label: "Review the shortlist", detail: "Receive ranked companies with evidence." },
];

export default function Home() {
  return (
    <main className="min-h-screen bg-[#f4f7fb] text-[#0b1739]">
      <header className="border-b border-[#dce3ef] bg-white">
        <div className="mx-auto flex max-w-[1480px] items-center justify-between px-5 py-4 sm:px-8 lg:px-12">
          <a href="#top" className="flex items-center gap-3" aria-label="Venture Sourcing Lab home">
            <span className="grid h-10 w-10 place-items-center rounded-xl bg-[#0b1739] text-white shadow-[0_8px_22px_rgba(11,23,57,0.18)]">
              <FileSearch size={20} aria-hidden="true" />
            </span>
            <span>
              <span className="block text-[0.72rem] font-bold uppercase tracking-[0.2em] text-[#4e6084]">Venture</span>
              <span className="block text-base font-bold tracking-[-0.02em]">Sourcing Lab</span>
            </span>
          </a>
          <div className="flex items-center gap-3 text-sm font-semibold text-[#405173]">
            <Link className="rounded-lg px-3 py-2 text-[#175bc7] transition hover:bg-[#f0f4fa]" href="/companies">Company profiles</Link>
            <a className="hidden rounded-lg px-3 py-2 transition hover:bg-[#f0f4fa] sm:block" href="#methodology">Methodology</a>
            <span className="hidden items-center gap-2 rounded-full border border-[#cfe0db] bg-[#eff8f5] px-3 py-1.5 text-xs font-bold text-[#17624f] sm:inline-flex">
              <span className="h-2 w-2 rounded-full bg-[#16a47d]" aria-hidden="true" />
              Intake open
            </span>
          </div>
        </div>
      </header>

      <div id="top" className="mx-auto grid max-w-[1480px] gap-8 px-5 py-8 sm:px-8 lg:grid-cols-[minmax(280px,0.72fr)_minmax(600px,1.28fr)] lg:px-12 lg:py-12">
        <section className="flex flex-col lg:sticky lg:top-8 lg:h-[calc(100vh-4rem)] lg:min-h-[680px] lg:max-h-[860px]">
          <div>
            <p className="mb-5 inline-flex items-center gap-2 text-sm font-bold uppercase tracking-[0.16em] text-[#175bc7]">
              <span className="h-px w-8 bg-[#175bc7]" aria-hidden="true" />
              Thesis-led discovery
            </p>
            <h1 className="max-w-xl text-[clamp(2.6rem,5vw,5.4rem)] font-semibold leading-[0.94] tracking-[-0.055em] text-[#071432]">
              Find the companies that fit.
            </h1>
            <p className="mt-7 max-w-xl text-lg leading-8 text-[#53627f]">
              Turn an investment thesis into a focused sourcing brief. We structure the criteria, screen public funding announcements, and rank the strongest opportunities with supporting evidence.
            </p>
          </div>

          <div id="methodology" className="mt-10 border-y border-[#d4deed] py-7 lg:mt-auto">
            <div className="grid gap-5 sm:grid-cols-3 lg:grid-cols-1 xl:grid-cols-3">
              {workflow.map((item) => (
                <div key={item.number} className="grid grid-cols-[auto_1fr] gap-3 sm:block lg:grid lg:grid-cols-[auto_1fr] xl:block">
                  <span className="font-mono text-xs font-bold text-[#175bc7]">{item.number}</span>
                  <div>
                    <h2 className="mt-0 font-bold sm:mt-2 lg:mt-0 xl:mt-2">{item.label}</h2>
                    <p className="mt-1 text-sm leading-6 text-[#64728c]">{item.detail}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="mt-6 grid gap-3 text-sm text-[#52617d] sm:grid-cols-2 lg:grid-cols-1 xl:grid-cols-2">
            <div className="flex items-center gap-3"><ShieldCheck size={18} className="text-[#175bc7]" /> Public-data research workflow</div>
            <div className="flex items-center gap-3"><Database size={18} className="text-[#175bc7]" /> Evidence retained with every result</div>
          </div>
        </section>

        <section aria-labelledby="brief-title" className="overflow-hidden rounded-[1.6rem] border border-[#d7dfeb] bg-white shadow-[0_24px_80px_rgba(20,45,90,0.10)]">
          <div className="border-b border-[#e1e7f0] bg-[#0b1739] px-6 py-6 text-white sm:px-8">
            <div className="flex flex-wrap items-end justify-between gap-4">
              <div>
                <p className="text-xs font-bold uppercase tracking-[0.18em] text-[#8fb7ff]">New sourcing request</p>
                <h2 id="brief-title" className="mt-2 text-2xl font-semibold tracking-[-0.025em] sm:text-3xl">Build your search brief</h2>
              </div>
              <span className="flex items-center gap-2 rounded-full border border-white/15 bg-white/10 px-3 py-2 text-xs font-semibold text-[#dce8ff]">
                About 4 minutes <ArrowUpRight size={14} aria-hidden="true" />
              </span>
            </div>
          </div>
          <SourcingForm />
        </section>
      </div>
    </main>
  );
}
