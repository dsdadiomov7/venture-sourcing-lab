import { SiteHeader } from "@/components/site-header";
import { CompanySearch } from "../company-search";

export default function Home() {
  return <div className="min-h-screen bg-background text-foreground"><SiteHeader active="search" /><CompanySearch /></div>;
}
