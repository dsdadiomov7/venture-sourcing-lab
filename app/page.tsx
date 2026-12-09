import { SiteHeader } from "@/components/site-header";
import { weeklyList } from "@/lib/shortlist/store";
import { WeeklyShortlist } from "./weekly-shortlist";

export const dynamic = "force-dynamic";

export default async function Home() {
  const live = await weeklyList().catch(error => {
    console.error("Weekly shortlist unavailable", error);
    return null;
  });
  return <><SiteHeader /><WeeklyShortlist live={live} /></>;
}
