import Link from "next/link";
import { Search } from "lucide-react";

export function SiteHeader({ active = "search" }: { active?: "search" | "profiles" }) {
  return <header className="border-b border-border bg-white">
    <div className="mx-auto flex min-h-20 max-w-7xl flex-wrap items-center justify-between gap-4 px-5 py-4 sm:px-8">
      <Link href="/" className="flex items-center gap-3 font-semibold tracking-tight" aria-label="Venture Sourcing Lab home"><span className="grid size-9 place-items-center rounded-lg bg-[#101b35] text-white"><Search size={18} /></span>Venture Sourcing Lab</Link>
      <nav aria-label="Main navigation" className="flex gap-1 text-sm font-medium">{([{ key: "search", href: "/", label: "Search" }, { key: "profiles", href: "/companies", label: "Company profiles" }] as const).map(item => <Link key={item.key} href={item.href} aria-current={active === item.key ? "page" : undefined} className={`rounded-lg px-3 py-2 transition ${active === item.key ? "bg-[#edf3ff] text-[#245eea]" : "text-muted-foreground hover:bg-muted"}`}>{item.label}</Link>)}</nav>
    </div>
  </header>;
}
