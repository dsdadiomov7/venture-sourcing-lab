"""Materialize the manually researched, source-attributed description snapshot.

The index is the immutable R1 workbook order. No human label is used here.
Excerpts are limited to 25 whitespace-delimited words per source; a trailing
ellipsis explicitly identifies a truncated sentence. These are company claims,
not independently verified product-performance claims.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# index | source URL | excerpt | identity / source-selection note
SOURCE_ROWS = '''
0|https://www.huskeys.io/product|Your entire stack - from legacy CDNs, WAFs and edge services to AI-driven traffic sources & applications - is the muscle.|Huskeys network edge security product; exact distinctive brand. Not an insurance company.
1|https://healiahealth.com/|Healia helps employers reduce their healthcare costs significantly while providing families a benefit that covers up to 100% of their out-of-pocket costs.|Brand and dual-income household benefit match supplied headline.
2|https://swiftride.net/services|Whether you're driving for Uber, DoorDash, Instacart, or any other gig platform Swift Ride gives you the wheels to earn without the baggage of ownership.|Vehicle access for gig workers matches supplied headline and company LinkedIn swift-ride-llc.
3|https://www.regentcraft.com/|We develop and manufacture all-electric Seaglider™ vessels for fast, safe coastal transportation – with zero emissions.|Official homepage links its August 27, 2026 Series B announcement.
5|https://www.neuralkart.com/|AI that prevents risk on-site and automates insurance off it. One AI platform across the risk lifecycle, from safety inspection to claims settlement.|Insurance AI platform; not the similarly named Mario Kart research project.
6|https://www.rize.farm/|Fintech, AI and new production systems addressing resource constrained and unsustainable rice farming|Rize Pte Ltd agritech and rice farming; exclude time-tracking and education namesakes.
7|https://www.glycotest.com/glycotest-hcc-panel-completes-successful-clinical-product-evaluation/|Glycotest is a private liver disease diagnostics company commercializing novel clinical laboratory testing services for patients at risk for liver cancers and fibrosis-cirrhosis.|Official release explicitly names Glycotest Inc.; description is historical company text, retrieved now.
8|https://firelight.finance/articles/introducing-firelight-protocol|At its core, the Firelight Protocol establishes a market for on-chain DeFi cover, where collateral contributed through Firelight helps provide protection for the broader DeFi ecosystem.|Protocol, XRP and DeFi cover match original headline. Do not use similarly named wallet sites.
9|https://soundhealth.life/blogs/press/soundhealth-raises-12-25m-to-accelerate-growth-of-its-ai-enabled-non-invasive-devices-for-breathing-and-sleep-disorders|SoundHealth, a leader in personalized, AI-enabled non-invasive medical and wellness devices|Official announcement matches SoundHealth in multi-company headline; Assured is a separate company. $12.25M is cumulative funding in this release.
10|https://www.linkedin.com/company/baylorgenetics|Baylor Genetics is a leading diagnostic genomics partner offering a full spectrum of clinically relevant genetic testing, including Whole Genome Sequencing, Whole Exome Sequencing, and focused panels.|Brand-level description. Official lab license identifies Baylor Genetics Holdings Inc.; address and phone match SEC filing.
11|https://www.linkedin.com/company/410-medical|410 Medical is a medical device company dedicated to developing innovative products that enable clinicians to improve care for critically ill patients.|Exact company LinkedIn; official 410medical.com funding announcement also identifies 410 Medical Inc.
12|https://entrustglobal.com/blue-ocean-fund/|We provide financing solutions to the global transportation industry with a focus on maritime.|Blue Ocean is EnTrust Global's investment strategy, not a separate startup.
13|https://fisent.com/|BizAI automates mission critical processes across a variety of business functions and industries.|Official Fisent product homepage; company news matches $4.3M funding headline.
14|https://www.investwithcherub.com/|Founders raising, angels investing, and creators turning audience into ownership, all in one place.|Founders/angels/creators network matches supplied article; not Cherub Fund.
15|https://kontext.security/about|Kontext builds runtime authorization infrastructure for AI agents, helping teams enforce least privilege, issue scoped credentials, and audit every tool call.|AI runtime security domain and $4M announcement match original headline.
16|https://www.corgi.insure/|Corgi is an AI-native, full-stack insurance platform built for technology companies.|Official footer explicitly names Corgi Insurance Services Inc., the filed entity; platform description does not imply producer is underwriting carrier.
17|https://news.convex.dev/convex-raises-57m/|Software is now written by developers and their agents together, and both need a backend that keeps up. That's Convex.|Official $57M Series B announcement matches original article. Not the Convex insurance group.
18|https://www.getteal.com/|A women's health company on a mission to eliminate cervical cancer through comfortable, accurate at-home screening.|At-home cervical screening and Teal Wand match supplied funding headline.
20|https://www.metlife.com/retirement-and-income-solutions/structured-settlements/|Met Tower Life then makes periodic payments directly to the claimant under the annuity contract.|Parent official page explicitly identifies Metropolitan Tower Life Insurance Company as issuer. Preserve subsidiary scope.
21|https://sherpahq.ai/|One platform across every worker type, fully autonomous from intake and classification to sourcing, contracting, onboarding, billing and payment.|Homepage $2.2M preseed and founders match Seedcamp release; exclude travel and other Sherpa namesakes.
22|https://www.critmatgroup.com/|Critical Materials Group eliminates single points of failure in military-grade explosive materials supply.|CMG expanded to Critical Materials Group using matching energetics seed announcement.
24|https://consint.ai/about-us/|Founded in 2020, Consint.ai was created with a clear purpose — to transform the Healthcare, Insurance and Financial ecosystems through cutting-edge Artificial Intelligence.|Exact brand and AI healthcare/insurance business match supplied headline.
25|https://collplant.com/about-us/|CollPlant is a regenerative and aesthetic medicine company developing innovative technologies and products for tissue regeneration and organ manufacturing.|Exact issuer brand; official investor pages link CLGN and SEC filings.
26|https://www.pacificlife.com/home/about.html|From annuities to life insurance, we provide the tools, resources, and support to help financial advisors and brokers deliver exceptional value and long-term results.|Official group site; company prospectus identifies Pacific Life Insurance Company. Established insurer, not inferred venture round.
27|https://www.tsmc.com/download/careers/Company_Info_EN.pdf|TSMC pioneered the pure-play foundry business model with an exclusive focus on manufacturing customers’ products.|Official company document. Arizona investment story refers to manufacturer, not venture funding.
29|https://www.venusaero.com/|the Venus Rotating Detonation Rocket Engine (RDRE) is a proven, breakthrough technology that will revolutionize propulsion for space, defense, and commercial high-speed flight.|Product excerpt; official newsroom Series B corroborates identity. Performance wording is the company's claim.
30|https://ir.athene.com/|Athene is a leading retirement solutions company|Official investor relations page; retirements/insurance group, not a newly inferred startup.
31|https://cloverleafbio.com/|Developing a new class of RNA therapeutics to revolutionize cancer therapy.|Official homepage links $33M seed announcement matching original evidence.
32|https://www.gainencore.ai/|Your best people can only be at one place at a time. Encore turns their expertise into AI agents - everywhere and always on.|Official domain matches company $30M announcement; previously Insait. Exclude namesakes.
33|https://precisiondigitalhealth.com/about/|Precision Digital Health is a team of experienced clinical research professionals dedicated to accelerating patient therapy innovation.|15615 Alton Parkway, Irvine and management match accession 0002144484-26-000001.
34|https://trucksup.com/|TrucksUp is a leading truck booking app that helps truck owners, drivers, and transporters find loads faster and manage trips efficiently.|India truck logistics service matches original funding headline.
35|https://www.piedmontstonecenter.com/|Piedmont Stone Center utilizes the mobile lithotripter to provide non-surgical treatment using Extracorporeal Shock Wave Lithotripsy (ESL) of kidney stones to their patients.|Official treatment-locations page explicitly identifies Piedmont Stone Center PLLC.
37|https://handspring-new.webflow.io/faq|Handspring is a full-spectrum mental health practice serving children, young adults, and their families.|Company-hosted FAQ includes handspringhealth.com contact and exact service match; PRNewswire company announcement confirms $19M Series B identity.
39|https://www.linkedin.com/company/health-professionals-alliance|Health Professionals Alliance works with Dentists and Physicians to help them build equity in the ever changing healthcare landscape.|Company profile links hpamembers.com; official membership terms identify Health Professionals Alliance Inc.
40|https://www.panora.co/en/news/panora-raises-4-5m-seed-round|Panora, the AI platform for B2B insurance brokers|Official seed announcement; exclude unrelated Panora consumer app. News and company round amounts differ; labels unchanged.
42|https://www.flourish.health/|With Flourish Health, your kid can get expert care from home, so they can stay in school and recover in their community.|Youth serious mental-health service matches original article; exclude flourishhealth.com infusion and wellness namesakes.
43|https://www.lynchregen.com/about/|Lynch Regenerative Medicine is a leader and pioneer in regenerative biotherapeutics.|Official prescribing information identifies Lynch Regenerative Medicine LLC, Franklin TN.
44|https://primero.com/about|We are the AI transformation company of Latin America, helping the region's largest organizations modernize their operations with AI and unlock new revenue opportunities.|Primia product and Latin American enterprise AI match supplied funding story.
46|https://www.morganstanley.com/about-us|Morgan Stanley helps people, institutions and governments raise, manage and distribute the capital they need to achieve their goals.|Exact firm. Original stock price target headline is not a Morgan Stanley funding round.
47|https://www.integral.de/en|Accounting, payroll, annual financial statements, and advisory, all from a single source.|German AI accounting service matches Series A article and investor counsel announcement; exclude insurance namesakes.
48|https://pairidex.com/contact/|Pairidex is the developer of FusionMRD™, a droplet digital PCR assay designed to enable accurate detection of gene fusions in blood cancer.|Cancer MRD testing and company identity match original article; exclude pairidex.org gaming site.
49|https://www.axle.insure/|Every industry handles insurance differently. We embed into your workflows, understand your requirements, and build around how you operate.|Axle insurance data workflow company, not Axle Trucking Insurance broker. Original TFN article identifies workflow startup.
'''

MISSING = {
    4: ('no_verified_company_page', 'Exact-name searches found filing and directory records but no verified official website or company LinkedIn description.'),
    19: ('no_verified_company_page', 'A Gust profile describes 5th Medical, but no official website or company LinkedIn page was verified; excluded under source policy.'),
    23: ('no_verified_company_page', 'Exact-name searches found filings and registry records, without a verified official website or company LinkedIn page.'),
    28: ('no_verified_company_page', 'Exact-name searches did not connect the Evergreen CO issuer to an official site; unrelated Mycelia namesakes excluded.'),
    36: ('description_unavailable', 'Gastro Health physician pages list the exact procedure center, but no entity-specific company overview was located; generic parent text excluded.'),
    38: ('no_verified_company_page', 'Insurance industry classification alone cannot establish operating brand; no verified official page for AAI Management Aggregator LLC.'),
    41: ('identity_unresolved', 'Trademark records suggest Forevercare but no verified company website/LinkedIn link to this issuer; namesakes excluded.'),
    45: ('description_unavailable', 'Exact North Dallas entity appears in SEC and NPI records; no verified entity-specific company description located. Parent description not substituted.'),
}


def main():
    labels_path = ROOT/'data/labels/r1_2026-10-04.json'
    labels = json.loads(labels_path.read_text())
    sources = {}
    for line in SOURCE_ROWS.strip().splitlines():
        index, url, quote, note = line.split('|')
        words = quote.split()
        truncated = len(words) > 25
        sources[int(index)] = dict(description=' '.join(words[:25]) + (' …' if truncated else ''),
                                  source_url=url, source_type='linkedin_company' if 'linkedin.com' in url else 'official_website',
                                  quote_truncated=truncated, identity_note=note)
    records = []
    for index, row in enumerate(labels['records']):
        item = dict(review_id=row['review_id'], company_as_supplied=row['company_as_supplied'],
                    retrieved_date_utc='2026-10-05', attempted=True,
                    original_evidence_reference=f'data/labels/r1_2026-10-04.json#records/{index}/evidence')
        if index in sources:
            item.update(sources[index], status='sourced', description_kind='verbatim_excerpt_whitespace_normalized',
                        match_status='analyst_matched_not_independently_adjudicated')
            item['description_sha256'] = hashlib.sha256(item['description'].encode()).hexdigest()
        else:
            status, reason = MISSING[index]
            item.update(status=status, description=None, source_url=None, source_type=None, missing_reason=reason)
        records.append(item)
    result = dict(schema_version='1.0', scope='50-company R1 calibration set',
                  collected_date_utc='2026-10-05', records=records,
                  original_labels_sha256=hashlib.sha256(labels_path.read_bytes()).hexdigest(),
                  method=[
                      'Use supplied company name, evidence headline and source links as identity anchors; search official company pages and public company LinkedIn profiles.',
                      'Search fallback is used for opaque Google News URLs. Do not claim all original links resolved directly.',
                      'Manually select an available business overview or product excerpt; normalize whitespace and cap at 25 words. Not a standardized first-paragraph crawl.',
                      'No keyword-based rewriting, reviewer notes, labels or funding amounts are inserted into descriptions.',
                      'Missing or ambiguous company descriptions remain null. Do not substitute registry, news, unrelated namesake or generic parent descriptions.',
                      'Collection occurred after human labels were seen; this is not a blinded study and selection bias remains possible.',
                      'Current pages are not archived point-in-time descriptions for the June 30–September 27 funding window.',
                      'Company claims and analyst entity matches require further verification; no new eligibility or relevance labels are created.'
                  ])
    path=ROOT/'data/enrichment/r1_company_descriptions_2026-10-05.json'
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print(f'{len(sources)}/50 sourced; {len(MISSING)}/50 missing or unresolved')


if __name__ == '__main__':
    main()
