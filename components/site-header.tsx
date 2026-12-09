import Link from "next/link";
import { Search } from "lucide-react";

export function SiteHeader({ active = "shortlist" }: { active?: "shortlist" | "search" | "profiles" | "review" }) {
  return <header className="site-header border-b border-border bg-white">
    <div className="mx-auto flex min-h-16 max-w-6xl flex-wrap items-center justify-between gap-3 px-5 py-3 sm:px-8">
      <Link href="/" className="flex items-center gap-2.5 font-semibold tracking-tight" aria-label="Venture Sourcing Lab home"><span className="grid size-8 place-items-center rounded-[10px] bg-primary text-white"><Search size={16} aria-hidden="true" /></span>Venture Sourcing <span className="font-normal text-muted-foreground">Lab</span></Link>
      <nav aria-label="Main navigation" className="flex flex-wrap gap-1 rounded-full bg-muted/70 p-1 text-sm font-medium">{([{ key: "shortlist", href: "/", label: "Shortlist" }, { key: "search", href: "/funding-search", label: "Funding search" }, { key: "review", href: "/weekly-review", label: "Model comparison" }, { key: "profiles", href: "/companies", label: "Company profiles" }] as const).map(item => <Link key={item.key} href={item.href} aria-current={active === item.key ? "page" : undefined} className={`rounded-full px-4 py-1.5 transition ${active === item.key ? "bg-white text-foreground shadow-sm" : "text-muted-foreground hover:text-foreground"}`}>{item.label}</Link>)}</nav>
    </div>
  </header>;
}
