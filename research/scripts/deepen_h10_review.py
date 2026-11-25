"""Versioned, unscored H10 evidence revision requested by the reviewer.
Preserves original sample, candidate, packet and blank labels. No network or ML.
"""
import copy, hashlib, json
from pathlib import Path
import build_h10_packet as form
from prepare_development_expansion import keys
R=Path(__file__).resolve().parents[1]; OLD=R/'outputs/h10_review_2026-11-09'; O=R/'outputs/h10_deep_review_2026-11-09'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def sec(cik,acc):return f'https://www.sec.gov/Archives/edgar/data/{cik}/{acc}/primary_doc.xml'
LANDERS='https://www.linkedin.com/posts/ellamolonycook_%F0%9D%97%98%F0%9D%97%AE%F0%9D%97%BF%F0%9D%97%B9%F0%9D%98%86-%F0%9D%97%A6%F0%9D%98%81%F0%9D%97%AE%F0%9D%97%B4%F0%9D%97%B2-%F0%9D%97%99%F0%9D%97%B2%F0%9D%97%BA%F0%9D%97%AE%F0%9D%97%B9%F0%9D%97%B2-%F0%9D%97%99%F0%9D%97%BC%F0%9D%97%B0%F0%9D%98%82%F0%9D%98%80%F0%9D%97%B2%F0%9D%97%B1-activity-7366494695310438402-2FU2'
# status indicates information completeness, never a relevance rating.
# fields contain factual entity/business context only, not suggested judgments.
E={
1:dict(status='business_context',fields=['','Real-estate investment offering entity.','','Real-estate finance.'],
 finding='EMIP 27 is a Delaware LLC based in New York. Its filing identifies EM Manager LLC as managing member and names Charles Clinton, Marious Sjulsen and Michael Stern as officers of that manager. AltStreet explicitly associates this specific issuer with EquityMultiple; EquityMultiple’s team page corroborates the executive names.',
 limit='The EquityMultiple association is supported by a secondary issuer record and matching executives, not a retrieved issuer-specific platform contract. No specific property or operating software product is established.',
 sources=[(sec(2132759,'000213275926000001'),'SEC filing; indexed text'),('https://altstreet.investments/deals/emip-27-llc','Secondary exact-issuer record'),('https://altstreet.investments/edgar/2132759','Secondary filing transcription'),('https://equitymultiple.com/team','Platform team page')],related=['EM Manager LLC','EquityMultiple'],
 funding='SEC reports securities sold of $2,090,000 in an indefinite offering, not a confirmed venture-round size. AltStreet’s offering page calls that figure the offering amount; the filing distinguishes it from total offering size.'),
3:dict(status='partial',fields=['','','',''],
 finding='The exact South Carolina LLC is identified in its SEC filing. Richard J. Redican is an officer through Pintail Developers LLC, which the filing names as issuer manager. The filing discusses compensation connected with a project.',
 limit='The underlying project and business activity remain unverified. Do not substitute similarly named golf clubs or assume the Greenville Pintail commercial-real-estate website is the same manager.',
 sources=[(sec(2158624,'000215862426000001'),'SEC filing; indexed text'),('https://specstream.ai/data/form-d/company/cardinal-club-llc-2158624','Secondary filing transcription')],related=['Pintail Developers LLC']),
4:dict(status='partial',fields=['','','',''],
 finding='The Durham biotechnology issuer names Craig LaBoda, Nicholas Pinkin and Sean Burrows in filing records. LinkedIn search results associate LaBoda and Pinkin with Toggle Bio. A company directory identifies togglebio.com and the same Durham address.',
 limit='The candidate website was inaccessible and LinkedIn profiles could not be opened. Biotechnology is a broad classification, not enough to infer a therapeutic, diagnostic or software product.',
 sources=[(sec(2158695,'000215869526000001'),'SEC filing; indexed text'),('https://www.cbinsights.com/company/toggle-bio','Secondary company directory'),('https://www.linkedin.com/in/craiglaboda','Search-index lead; direct access failed'),('https://www.linkedin.com/in/nick-pinkin','Search-index lead; direct access failed')],related=[]),
6:dict(status='business_context',fields=['','Real-estate entity conducting a private equity offering.','','Real estate; issuer reports Other Real Estate.'],
 finding='The exact Texas LLC in Prosper reports Other Real Estate in its September 30 SEC filing. Raghu Raj Reddy Buchannagari is named as promoter and signs as manager. This supports a broad real-estate description even without a company website.',
 limit='Specific properties and operating services remain unknown. A related-name B3R Investments/Dakuri record was not treated as proof of this issuer’s assets.',
 sources=[(sec(2057272,'000119312526408209'),'SEC filing; indexed text'),('https://www.formds.com/issuers/b3r-estates-llc','Secondary filing transcription')],related=[],
 funding='The September filing reports a $5M offering and zero sold, with first sale yet to occur. It does not establish a completed funding round or current offering availability.'),
11:dict(status='business_context',fields=['','Real-estate investment offering entity.','','Real estate.'],
 finding='Raveum-PVC-Texas-D1 is a Delaware LLC with an Austin address, reporting Other Real Estate and naming Kabir Israni as CEO. Raveum’s own page names Israni as founder/CEO and describes cross-border investment in U.S. commercial property.',
 limit='A relationship to Raveum is strongly suggested by the distinctive name, officer and location. The exact ownership relationship and property were not independently established. Raveum platform capabilities are not attributed to the LLC.',
 sources=[(sec(2156945,'000215694526000001'),'SEC filing; indexed text'),('https://www.formds.com/issuers/raveum-pvc-texas-d1-llc','Secondary filing transcription'),('https://www.raveum.com/company/about','Related platform page')],related=['Raveum Inc.'],
 funding='The filing reports $200,500 sold but zero investors. Preserve this inconsistency; neither value is a verified venture-round amount.'),
12:dict(status='business_context',fields=['People navigating the marital home during divorce.','Technology-enabled platform focused on marital-home issues in divorce.','','Divorce-related housing services.'],
 finding='Jeffrey A. Landers explicitly describes Marital Home Holdings Inc. in a public LinkedIn comment as a tech-enabled platform focused on the marital home in divorce. The founder name matches the SEC filing and a 1752vc founder testimonial.',
 limit='The founder statement is historical (displayed as 12 months old), not a current detailed product specification. His separate Hello Monthly Income agency offers life/disability insurance, but no verified legal link allows those services to be assigned to this issuer. Actual features and deployment remain uncertain.',
 sources=[(LANDERS,'Founder-authored public LinkedIn comment'),('https://www.1752.vc/testimonials-startups','Accelerator founder identification'),(sec(2155189,'000215518926000001'),'SEC filing; indexed text'),('https://hellomonthlyincome.com/about/','Separate founder business; contextual lead only')],related=[],
 funding='The founder’s historical pre-seed fundraising comment is not confirmation of current stage or an open raise. SEC filing category Insurance does not establish a specific insurance product.'),
14:dict(status='partial',fields=['','','',''],
 finding='The Pennsylvania issuer reports Insurance and names Deborah Kessler as president of its manager. Pagoda Realty’s own page identifies a Deborah Kessler as president of Skyline Settlement Services at the same street address, with suite 209 rather than 209A.',
 limit='This is a plausible title/settlement-services connection, not proof that Skyline Investors is the operating business or owns it. Do not attach the unrelated Los Angeles Skyline Investors investment firm. Specific issuer capabilities remain unknown.',
 sources=[(sec(2157173,'000215717326000001'),'SEC filing identity link'),('https://www.streetinsider.com/SEC%2BFilings/Form%2B%2BD%2B%2B%2B%2B%2B%2B%2B%2B%2B%2BSkyline%2BInvestors%2C%2BLLC/27106982.html','Republished filing'),('https://www.pagodarpm.com/agents/deborah-kessler/','Related-person lead; legal link unconfirmed')],related=[]),
15:dict(status='business_context',fields=['','Commercial real-estate offering entity.','','Commercial real estate.'],
 finding='The exact DF Marquis issuer is in Jeffersonville, Indiana, incorporated in Kentucky. Its Form D reports Commercial within the real-estate classification; filing-based directories identify commercial real estate. Officers include Thomas Floyd and Kacie Allyn Wilkinson.',
 limit='A Marquis Apartments entity shares an officer and address context, but a direct ownership or specific-property link was not established. Do not treat the two issuers as interchangeable.',
 sources=[(sec(2155049,'000215504926000001'),'SEC filing; indexed text'),('https://specstream.ai/data/form-d/company/df-marquis-llc-2155049','Secondary filing transcription'),('https://altmountain.com/fund/df-marquis-llc-2155049/','Secondary fund directory')],related=[]),
16:dict(status='business_context',fields=['','Property-investment entity.','Conducts an offering connected with a property purchase.','Commercial real estate.'],
 finding='The exact Cincinnati issuer reports commercial real estate and names Jered Sturm. Its SEC disclosure explicitly ties payments to a percentage of a property purchase price, providing evidence of property-investment activity beyond the company name.',
 limit='SNS Management has a matching executive and street address in a company-profile source, but no direct legal ownership or exact Lakeside property link was established. No property-management technology is attributed to the issuer.',
 sources=[(sec(2157680,'000215768026000001'),'SEC filing; indexed text'),('https://www.formds.com/issuers/lakeside-landing-investment-group-llc','Secondary filing transcription'),('https://www.indeed.com/cmp/Sns-Management-1','Related-company lead only')],related=[]),
17:dict(status='business_context',fields=['','Commercial real-estate entity.','','Commercial property.'],
 finding='The exact Waukesha issuer is classified as commercial real estate. Filing records name Michael A. Faber and Capstone Development Company, with the latter described as manager. Indexed Oak Creek municipal records name Creek Two Land and Michael Faber in a property-planning matter, with the same Capstone office address.',
 limit='Municipal PDFs returned 404 on direct retrieval, so their indexed text is corroborating context only. A specific property use or tenant is not included in the model description.',
 sources=[(sec(2155058,'000215505826000001'),'SEC filing; indexed text'),('https://www.formds.com/issuers/creek-two-land-llc','Secondary filing transcription'),('https://specstream.ai/data/form-d/company/creek-two-land-llc-2155058','Secondary filing transcription'),('https://www.oakcreekwi.gov/home/showpublisheddocument/18905/638515588736630000','Municipal agenda search-index evidence; PDF not retrieved')],related=['Capstone Development Company']),
20:dict(status='business_context',fields=['','Real-estate mortgage-note holding entity.','Held a mortgage loan and assigned its note and mortgage to another lender.','Real-estate finance.'],
 finding='An SEC-filed September 23 mortgage agreement explicitly identifies FC Pompano A Note BH LLC as the existing lender in a chain of mortgage assignments for property at 425–475 E. Atlantic Boulevard in Pompano Beach. The agreement documents assignment onward to LoanCore Capital Credit REIT.',
 limit='This supports a mortgage-investment role, not a software platform. The note was assigned onward; do not imply the entity still holds that loan today.',
 sources=[('https://www.sec.gov/Archives/edgar/data/1795851/000166357726000311/ex10_2.htm','SEC-filed transaction agreement'),(sec(2155416,'000181455426000203'),'Issuer Form D identity link')],related=[]),
21:dict(status='partial',fields=['','','',''],
 finding='The New York-addressed Delaware LLC reports Retailing and names Jay Deepak Rao and Forest Hu. A similarly named fashion website was found, but its legal terms identify Lybirds Limited in England and Wales, not this issuer.',
 limit='The website match is rejected absent evidence linking the entities. The exact issuer’s merchandise, service and business model remain unknown; a retailing classification alone does not establish them.',
 sources=[(sec(2155609,'000215560926000001'),'SEC filing; indexed text'),('https://www.formds.com/issuers/curated-drops-llc','Secondary filing transcription'),('https://www.curatedrops.com/pages/terms-and-conditions','Rejected match: different legal entity')],related=[]),
26:dict(status='partial',fields=['','','',''],
 finding='AlphaPepe’s project website describes an ALPE crypto token and an ecosystem marketed around AI-assisted decentralized exchange analysis, token rewards and a marketplace. This supplies project context for the polluted company-name field.',
 limit='The legal operating entity and exact headline-to-issuer match remain unverified. Promotional claims are not independently tested. A token presale is not a confirmed venture-equity financing. Project context is shown to the reviewer but excluded from model input while entity identity is unresolved.',
 sources=[('https://www.alphapepe.io/','Project website; issuer identity unverified')],related=[])
}
def build():
    if O.exists():raise ValueError('Preserve existing revision; choose a new version.')
    O.mkdir()
    old=json.loads((OLD/'review-packet.json').read_text()); p=copy.deepcopy(old)
    protocol=json.loads((OLD/'protocol.json').read_text()); protected={tuple(k) for k in protocol['protected_keys']}
    assert set(E)=={int(r['review_id'].split('-')[1]) for r in p['records'] if not r['description_sourced']}
    audit=[]; overlap=[]
    for r in p['records']:
        n=int(r['review_id'].split('-')[1]); baseline=copy.deepcopy(r)
        r['original_model_input']=r['evidence_description']
        if n not in E:continue
        e=E[n]; fields=dict(zip(['Customer','Product','Workflow','Market'],e['fields']))
        r['evidence_fields']=fields
        r['evidence_description']=' '.join(k+': '+v for k,v in fields.items() if v)
        r['features']['product_description']=r['evidence_description']
        r['description_sourced']=bool(r['evidence_description'])
        r['evidence_tier']=e['status']; r['evidence_checked_on']='2026-11-09'
        r['evidence_note']=e['finding']+' LIMITS: '+e['limit']
        r['description_url']=e['sources'][0][0];r['additional_source_urls']=[u for u,t in e['sources'][1:]]
        if e.get('funding'):r['funding_note']=e['funding']+' No current open raise is confirmed.'
        r['research_sources']=[dict(url=u,type=t,checked_on='2026-11-09') for u,t in e['sources']]
        # Generic SEC/directory hosts and a related company are NOT issuer aliases.
        # Preserve original identity keys; check potential related-group names separately.
        identity=keys(baseline); relationkeys=set()
        for name in e['related']:relationkeys.update(k for k in keys({'company':name}) if k[0]=='name')
        hits=(identity|relationkeys)&protected
        if hits:overlap.append(dict(review_id=r['review_id'],hits=sorted(hits)));r['evaluation_eligible']=False
        audit.append(dict(review_id=r['review_id'],company=r['company'],**e,checked_on='2026-11-09',model_input=r['evidence_description']))
    p['version']='h10-deep-review-v2';p['supersedes_packet_sha256']=digest(OLD/'review-packet.json')
    p['purpose']='Unscored evidence revision requested by user before labels; frozen candidate unchanged.'
    p['source_policy']='Includes filing-derived business categories, issuer disclosures and attributed secondary evidence. Related-company capabilities are not inherited without an entity link.'
    save('review-packet.json',p); ph=digest(O/'review-packet.json')
    template=dict(version='h10-deep-labels-v2',packet_sha256=ph,labels_frozen=False,records=[dict(review_id=r['review_id'],company=r['company'],public_fit=None,strategic_priority=None,reviewer_note='') for r in p['records'] if r['evaluation_eligible']])
    save('labels-template.json',template);save('research-audit.json',dict(records=audit,method='Exact-name/CIK, officer and address searches; filing disclosures, primary entity pages, related-business leads and secondary records. Search-index-only and failed retrievals explicitly identified. No relevance scores used.'))
    amendment=dict(reason='Reviewer requested deeper research after finding useful EMIP 27 information omitted by the official-product-site-only approach.',
      timing='Before test predictions and before any H10 ratings submitted in this conversation.',
      amendment='Broaden evidence beyond official product websites/LinkedIn to exact-issuer filing context and clearly attributed corroborating sources. Add narrow business summaries for 8 cases; retain empty model inputs for 5 unresolved cases. All 13 receive research notes.',
      analyst_exposure='Reviewer highlighted EMIP 27 real-estate evidence. No numerical relevance labels were supplied, but this is reviewer-prompted enrichment, not fully reviewer-independent evidence collection.',
      evaluation='Use the same frozen candidate and keyword rules; no training. Report results on original 17 sourced records separately from 8 newly contextualized cases and 5 abstentions. Do not attribute coverage gains to model training. Keep valid-cutoff and unknown-label policies from original protocol.',
      unchanged=['30 selected IDs and order','17 earlier evidence descriptions','model coefficients and vocabulary','keyword baseline','label rubric','no predictions before frozen labels'],
      original_sha256={n:digest(OLD/n) for n in ['protocol.json','selection.json','model.json','keyword-baseline.json','review-packet.json']})
    save('protocol-amendment.json',amendment)
    form.O=O
    form.JS=form.JS.replace('venture-h10-','venture-h10-deep-').replace('h10-review-answers.json','h10-deep-review-answers.json')
    form.render(p['records'],template)
    h=(O/'review.html').read_text().replace('INDEPENDENT REVIEW H10','EVIDENCE-EXPANDED REVIEW H10 · V2').replace('Company source ','Evidence source ')
    h=h.replace('Insufficient verified product information. Use Unknown if the evidence does not support a judgment; you do not need to guess.','Partial research findings are below. The exact entity or its capabilities remain uncertain; use Unknown if these findings do not support a judgment.')
    h=h.replace('Company descriptions were checked November 9. Some records have insufficient information; Unknown is a useful answer.','Research was checked November 9. This version adds SEC, secondary-source and related-entity findings for all 13 previously sparse records: eight now have narrow business context and five remain partial. Evidence links and limitations appear on each card. Unknown remains a useful answer.')
    h=h.replace('Review all 30, then download','Use this version instead of the earlier form. Earlier-version answer files have a different evidence hash; preserve any saved copy for reconciliation in chat. Review all 30, then download')
    (O/'review.html').write_text(h)
    unchanged=all(a['evidence_description']==b['evidence_description'] for a,b in zip(old['records'],p['records']) if a['description_sourced'])
    assert unchanged and len(p['records'])==30 and len(audit)==13
    assert [r['stable_company_id'] for r in p['records']]==[r['stable_company_id'] for r in old['records']]
    assert all(r['public_fit'] is None for r in p['records'])
    assert sum(r['description_sourced'] for r in p['records'])==25
    save('validation.json',dict(sample_count=30,rechecked=13,new_business_context=8,remaining_partial=5,total_model_inputs=25,original_descriptions_unchanged=unchanged,overlap_exclusions=overlap,labels_added=0,test_predictions_generated=False,model_retrained=False,identity_check_note='Original identity keys plus named related-group checks. Generic SEC/directory domains and uncertain brand connections are not treated as exact issuer identities.'))
    lines=['# H10 deeper research — November 9, 2026','', 'All 13 previously insufficient entries were revisited. Eight now have narrow business context; five retain partial information. These are evidence-completeness assessments, not relevance labels. The model is unchanged and has not scored this sample.','', '| Record | Findings | Remaining limitation |','|---|---|---|']
    for a in audit:lines.append('| '+a['review_id']+' '+a['company']+' | '+a['finding']+' | '+a['limit']+' |')
    lines+=['','## Sources by record','']
    for a in audit:
        lines+=['### '+a['review_id']+' — '+a['company'],'']
        lines += ['- ['+t+']('+u+')' for u,t in a['sources']]
        lines+=['']
    lines+=['## What this means for the study','','Missing official websites do not imply missing useful evidence. Filing-derived business categories can support broad screening while leaving product specifics unknown. Conversely, shared names, founders or addresses do not prove two legal entities are the same. The revised packet makes these distinctions explicit.','', 'The source policy changed at the reviewer’s request before scoring. This is an enrichment change, not a trained-model improvement. Report the original 17-description subset separately from the eight new descriptions, plus all abstentions. Retain the original packet and model hashes. No user relevance ratings have been inferred or assigned.']
    (O/'FINDINGS.md').write_text('\n'.join(lines)+'\n')
    (O/'README.md').write_text('# Updated H10 review\n\nOpen review.html, rate all 30 records, download h10-deep-review-answers.json and upload it in the project conversation. No Terminal needed. Use this version instead of the first form. If you already saved earlier answers, keep that file and upload it for explicit reconciliation; the new form intentionally rejects its old evidence hash.\n\nAll 13 sparse entries now include research findings and sources. Eight have narrow business context suitable for model input under the documented policy amendment; five remain partial, with empty model input. Twenty-five inputs does not mean 25 complete product profiles. Use Unknown when remaining uncertainty prevents a relevance judgment.\n\nThe 17 earlier descriptions, sample order, candidate and keyword baseline are unchanged. No labels, predictions, performance metrics, retraining or deployment were created. Read FINDINGS.md and protocol-amendment.json for limitations and source-policy changes. Model artifacts remain in ../h10_review_2026-11-09/.\n')
    save('manifest.json',dict(script_sha256=digest(Path(__file__)),renderer_sha256=digest(Path(form.__file__)),files_sha256={p.name:digest(p) for p in sorted(O.iterdir()) if p.is_file()}))
    print(json.dumps(json.loads((O/'validation.json').read_text()),indent=2))
if __name__=='__main__':build()
