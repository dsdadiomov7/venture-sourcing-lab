# Public Source Register

Every source must be reviewed for access terms before automated collection. This register begins as a planning document; no source is approved merely because it appears below.

| Source category | Intended use | Collection method | Status | Notes |
| --- | --- | --- | --- | --- |
| Company press releases | Primary financing and product evidence | RSS, permitted page retrieval, or manual export | To review | Prefer direct company evidence |
| Investor announcements | Investor participation and thesis context | RSS, permitted page retrieval, or manual export | To review | Preserve announcement URL |
| SEC Form D | As-filed private offering facts | Official quarterly bulk ZIPs | Access guidance reviewed 2026-09-24; 2025 Q1–Q4 imported | See `data/sec/README.md`; not a complete venture census |
| Venture/technology publications | Discovery and corroboration | Licensed API, RSS, or permitted export | To review | Avoid prohibited scraping |

For each approved source, record its owner, URL pattern, access method, terms review date, rate limit, retention rules, and fields used. Credentials must remain outside the repository.

## Discovery pilot: September 24, 2026

The 50 individually opened issuer announcements and dates are registered in
`data/pilot/announcements.json`. Hosts include PR Newswire, PRWeb, GlobeNewswire and
company-owned announcement pages. Wire releases are issuer statements, not
independent verification of performance claims.

Access: search-assisted page reading and assistant transcription of factual metadata
and short original paraphrases. No bulk crawler or full-text archive was created.
Public access does not establish permission for automated collection, article
retention or redistribution. Source-specific terms and rate limits remain unreviewed.
No access restrictions were bypassed.

### Sampling log

Search date: 2026-09-24. Publication year: 2025. Search queries combined funding,
Series A/B or seed with employee benefits, healthcare, insurance, enterprise software,
robotics and climate technology, initially restricting to issuer wire releases.
Company pages were preferred where discovered. Selection favored readable primary
financing evidence and useful schema edge cases. This is a convenience sample,
not a random or prevalence-representative sample.

Representative exact discovery queries:

- `site.prnewswire.com 2025 "Series B" "health" funding`
- `site.businesswire.com 2025 "Series A" "employee benefits"`
- `site.businesswire.com 2025 "Series A" robotics funding`
- `site.prnewswire.com/news-releases 2025 insurtech "funding"`
- `site.prnewswire.com/news-releases 2025 "seed" "raises" software`
- `site.prnewswire.com/news-releases 2025 climate "Series A"`
- `2025 funding Series A employee benefits Origin Kota Ben Pasito company announcement`
- `site.prnewswire.com/news-releases 2025 funding dental mental health benefits Series A`

Excluded: unrelated grants, out-of-year releases, ambiguous older announcements
republished with recent update dates and secondary summaries where issuer evidence
was available. This is not a complete candidate sampling frame. Live search can
change; the checked-in manifest defines the reproducible pilot version.

Before scaling: select permitted feeds/APIs or authorized exports, document a full
date/source sampling frame and exclusion log, and establish original-text retention
rights. These remain outstanding research requirements.
