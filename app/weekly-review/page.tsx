import { SiteHeader } from "@/components/site-header";
import { ReviewExplorer } from "./review-explorer";

export const metadata = { title: "Weekly ranking review | Venture Sourcing Lab" };

export default function WeeklyReviewPage() {
  return <><SiteHeader active="review" /><main className="review-page mx-auto max-w-6xl px-5 py-8 sm:px-8">
    <header className="review-intro">
      <p>November 23–29, 2026</p><h1>November model comparison</h1>
      <div>I graded the 22 companies that appeared in at least one of three shortlists. Six earned Medium and 16 earned Low. I later tested Qwen on this same group of 40 and a second week of 58 companies.</div>
    </header>
    <section className="review-panel" aria-labelledby="comparison-heading">
      <h2 id="comparison-heading">Which model found useful leads first?</h2>
      <table className="mt-4 w-full text-left text-sm">
        <caption className="sr-only">Companies graded Medium or High in each shortlist</caption>
        <thead><tr><th scope="col">Method</th><th scope="col">First five</th><th scope="col">First ten</th></tr></thead>
        <tbody>{[["Keyword rules","2 of 5","3 of 10"],["MiniLM classifier","3 of 5","3 of 10"],["Workflow-aware TF-IDF","2 of 5","4 of 10"]].map(([method,five,ten]) =>
          <tr className="border-t" key={method}><th scope="row" className="py-2 font-medium">{method}</th><td>{five}</td><td>{ten}</td></tr>)}</tbody>
      </table>
      <p className="mt-4">I used TF-IDF in this version of the app. It found one more relevant lead at ten, but MiniLM found more in the first five. When I tried counting two borderline Mediums as Low, TF-IDF and MiniLM tied at ten.</p>
      <p className="mt-2">I hadn’t graded the other 18 companies at this stage. I reviewed five more in November and two in December when I added Qwen. <a className="underline" href="https://venture-sourcing-lab.dsdadio.chatgpt.site/weekly-review">See the full two-week comparison</a>.</p>
    </section>
    <section className="review-intro mt-8" aria-labelledby="earlier-study">
      <p>November 13–19, 2026</p><h2 id="earlier-study">Explore the earlier head-to-head review</h2>
      <div>I ranked 30 funding signals with keywords and MiniLM. I then graded the 17 companies that made either shortlist. The two methods found the same number of useful leads, but they picked different companies.</div>
    </section>
    <ReviewExplorer />
  </main></>;
}
