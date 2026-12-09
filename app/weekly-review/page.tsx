import { SiteHeader } from "@/components/site-header";
import { ReviewExplorer } from "./review-explorer";

export const metadata = { title: "Weekly ranking review | Venture Sourcing Lab" };

export default function WeeklyReviewPage() {
  return <><SiteHeader active="review" /><main className="review-page mx-auto max-w-6xl px-5 py-8 sm:px-8">
    <header className="review-intro">
      <p>November 13–19, 2026</p><h1>Weekly ranking review</h1>
      <div>Two methods ranked the same 30 funding signals. An analyst reviewed the 17 companies that appeared in either top ten for their fit with Unum.</div>
    </header>
    <ReviewExplorer />
  </main></>;
}
