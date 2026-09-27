export const SOURCE_NAMES: Record<string, string> = { sec: "SEC Form D", prnewswire: "PR Newswire", globenewswire: "GlobeNewswire", finsmes: "FinSMEs", techfundingnews: "Tech Funding News", techcrunch: "TechCrunch", "google-news": "Google News funding search" };
function googleNews(query: string) { return "https://news.google.com/rss/search?q=" + encodeURIComponent(query) + "&hl=en-US&gl=US&ceid=US:en"; }
export const NEWS_SOURCES: Array<{ id: string; url: string; fallbackFor?: string }> = [
  { id: "prnewswire", url: "https://www.prnewswire.com/rss/news-releases-list.rss" },
  { id: "globenewswire", url: "https://www.globenewswire.com/RssFeed/subjectcode/17-Financing%20Agreements/feedTitle/GlobeNewswire%20-%20Financing%20Agreements" },
  { id: "finsmes", url: "https://www.finsmes.com/feed" },
  { id: "techfundingnews", url: "https://techfundingnews.com/feed/" },
  { id: "techcrunch", url: "https://techcrunch.com/category/venture/feed/" },
  { id: "google-news", url: googleNews('(raises OR raised OR secures) (funding OR seed OR "Series A" OR "Series B") (healthtech OR insurtech OR fintech OR AI OR workforce) when:7d') },
  ...["globenewswire", "finsmes", "techfundingnews"].map(id => ({ id: `${id}-indexed`, fallbackFor: id, url: googleNews(`site:${id}.com (raises OR raised OR secures OR funding OR financing) when:7d`) })),
];
