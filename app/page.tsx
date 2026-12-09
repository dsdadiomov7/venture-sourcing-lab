import { SiteHeader } from "@/components/site-header";
import { studyList } from "@/lib/shortlist/rank";
import { WeeklyShortlist } from "./weekly-shortlist";

export default function Home() {
  return <><SiteHeader /><WeeklyShortlist example={studyList} /></>;
}
