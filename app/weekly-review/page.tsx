import { SiteHeader } from "@/components/site-header";
import { ReviewExplorer } from "./review-explorer";

export const metadata = { title: "Weekly ranking review | Venture Sourcing Lab" };

export default function WeeklyReviewPage() {
  return <><SiteHeader active="review" /><main className="review-page mx-auto max-w-6xl px-5 py-8 sm:px-8">
    <header className="review-intro">
      <p>November 23–29, 2026</p><h1>Model comparison</h1>
      <div>Of 40 companies, 22 appeared in at least one top ten. David graded those 22 for their fit with Unum. Six were Medium and 16 were Low.</div>
    </header>
    <section className="review-panel" aria-labelledby="comparison-heading">
      <h2 id="comparison-heading">Which model found useful leads first?</h2>
      <table className="mt-4 w-full text-left text-sm">
        <caption className="sr-only">Companies graded Medium or High in each shortlist</caption>
        <thead><tr><th scope="col">Method</th><th scope="col">First five</th><th scope="col">First ten</th></tr></thead>
        <tbody>{[["Keyword rules","2 of 5","3 of 10"],["MiniLM classifier","3 of 5","3 of 10"],["Workflow-aware TF-IDF","2 of 5","4 of 10"]].map(([method,five,ten]) =>
          <tr className="border-t" key={method}><th scope="row" className="py-2 font-medium">{method}</th><td>{five}</td><td>{ten}</td></tr>)}</tbody>
      </table>
      <p className="mt-4">The live shortlist uses workflow-aware TF-IDF. Its one-company lead at ten disappeared when two borderline Medium grades were counted as Low. MiniLM surfaced more relevant companies in the first five.</p>
      <p className="mt-2">The other 18 companies were ungraded, so this study cannot tell us how many relevant leads every method missed.</p>
    </section>
    <section className="review-intro mt-8" aria-labelledby="earlier-study">
      <p>November 13–19, 2026</p><h2 id="earlier-study">Explore the earlier head-to-head review</h2>
      <div>Keywords and MiniLM ranked 30 funding signals. David reviewed the 17 companies that appeared in either top ten. Explore those grades below.</div>
    </section>
    <ReviewExplorer />
  </main></>;
}
