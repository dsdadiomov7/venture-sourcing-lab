"""Freeze returned U5 labels without changing evidence or invoking any model."""
import argparse
from collections import Counter
from datetime import date, datetime
import hashlib
import json
from pathlib import Path
import re
from openpyxl import load_workbook


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def unwrap_longtext(value):
    """Accept only exact string concatenation from Excel's LONGTEXT wrapper."""
    if not isinstance(value, str) or not value.startswith('='):
        return value
    def replace(match):
        literals = re.findall(r'"((?:[^"]|"")*)"', match[1])
        return '"' + ''.join(literals) + '"'
    return re.sub(r'_xlfn\._LONGTEXT\(("(?:[^"]|"")*"(?:,"(?:[^"]|"")*")*)\)', replace, value)


def json_value(v):
    return v.isoformat() if isinstance(v,(date,datetime)) else v


def main():
    parser=argparse.ArgumentParser()
    for name in ['review','original','packet','out']:
        parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args()
    if args.out.exists():raise ValueError('Preserve earlier imports; output must be new')
    packet=json.loads(args.packet.read_text())
    original=load_workbook(args.original,data_only=False)
    returned=load_workbook(args.review,data_only=False)
    if returned.sheetnames!=original.sheetnames:raise ValueError('Worksheet names changed')
    expected={r['review_id']:r for r in packet['records']}
    labels=[];seen=set()
    original_rows={original['Review'].cell(n,1).value:n for n in range(8,58)}
    equivalent_formula_changes=[];non_input_changes=[]
    for n in range(8,58):
        s=returned['Review'];rid=s.cell(n,1).value
        if rid not in expected or rid in seen:raise ValueError('Unknown or duplicate ID')
        seen.add(rid);r=expected[rid]
        if s.cell(n,2).value!=r['company']:raise ValueError('Company identity changed')
        public,priority,notes=[s.cell(n,c).value for c in [3,5,6]]
        allowed={'High','Medium','Low','Unknown'}
        if public not in allowed or priority not in allowed|{None}:raise ValueError('Invalid or missing label')
        if notes is not None and not isinstance(notes,str):raise ValueError('Notes must be literal text')
        if any(s.cell(n,c).data_type=='f' for c in [3,5,6]):raise ValueError('Input contains a formula')
        labels.append({'review_id':rid,'company':r['company'],'public_fit':public,'unum_priority':priority,'notes_verbatim':notes})
        for c in [1,2,4,7,8,9]:
            before=original['Review'].cell(original_rows[rid],c).value;after=s.cell(n,c).value
            if before!=after:non_input_changes.append({'sheet':'Review','cell':s.cell(n,c).coordinate,'before':json_value(before),'after':json_value(after)})
    for os in original:
        rs=returned[os.title]
        for n in range(1,max(os.max_row,rs.max_row)+1):
            for c in range(1,max(os.max_column,rs.max_column)+1):
                if os.title=='Review' and 8<=n<=57 and c<=9:continue
                if os.title=='Guide' and n==21 and c==2:continue
                before,after=os.cell(n,c).value,rs.cell(n,c).value
                if before==after:continue
                item={'sheet':os.title,'cell':os.cell(n,c).coordinate,'before':json_value(before),'after':json_value(after)}
                if os.title=='Evidence' and c==10 and unwrap_longtext(after)==before:
                    equivalent_formula_changes.append(item)
                else:non_input_changes.append(item)
    if non_input_changes:raise ValueError('Source content changed: '+json.dumps(non_input_changes))
    if returned['Guide']['B22'].value!=sha(args.packet):raise ValueError('Packet hash mismatch')
    labels.sort(key=lambda r:r['review_id'])
    result={
        'version':'unum-fresh-labels-2026-10-14-v1','protocol_version':packet['protocol_version'],
        'submitted_date_pacific':'2026-10-14','labels_frozen':True,'reviewer_count':1,
        'packet_sha256':sha(args.packet),'source_workbook_sha256':sha(args.review),
        'source_library_file_id':'libfile_fea23b9e8f2c8191b6dbe8b7ff78e24f',
        'public_fit_counts':dict(Counter(r['public_fit'] for r in labels)),
        'policy':'As submitted. Notes and priority are never model inputs. Unknown is not negative. Reviewer factual assertions are not independently verified company facts.',
        'records':labels
    }
    audit={
        'returned_workbook_sha256':sha(args.review),'original_workbook_sha256':sha(args.original),
        'packet_sha256':sha(args.packet),'record_count':len(labels),'unique_ids':len(seen),
        'blank_required_ratings':0,'public_fit_counts':result['public_fit_counts'],
        'priority_count':sum(r['unum_priority'] is not None for r in labels),
        'notes_count':sum(bool(r['notes_verbatim']) for r in labels),
        'priority_same_as_public_count':sum(r['unum_priority']==r['public_fit'] for r in labels),
        'source_text_or_identity_changes':non_input_changes,
        'equivalent_longtext_formula_rewrites':equivalent_formula_changes,
        'comparison_scope':'Cell values and formulas; row IDs support whole-table sorting. Formatting/cached values not compared. LONGTEXT string fragments rejoined exactly and checked against original URL.',
        'label_changes_by_importer':0,'real_company_scoring_performed_before_label_freeze':False,
        'review_minutes':returned['Guide']['B21'].value,
        'quality_observations':[
            'No High labels: High-class recall and ability to find top-priority opportunities cannot be estimated.',
            'Public fit and optional priority match on all 50 rows. Their agreement is not independent reviewer agreement.',
            'U5-023 is Low with note no idea. Preserve Low; do not retrospectively change it to Unknown.',
            'U5-029 is Low with note not differentiated. This may mix strategic preference with public capability fit.',
            'U5-041 supplies a business description in reviewer notes without a source URL. Preserve the frozen missing description; do not add the human text to model inputs.',
            'Several notes characterize entities with missing descriptions. Treat these as reviewer assertions, not verified business descriptions. Missing model evidence remains missing.'
        ]
    }
    args.out.mkdir(parents=True)
    for name,value in [('labels.json',result),('review-audit.json',audit)]:
        (args.out/name).write_text(json.dumps(value,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
    print(json.dumps({'records':len(labels),'counts':result['public_fit_counts'],'source_changes':len(non_input_changes),'equivalent_formula_rewrites':len(equivalent_formula_changes)}))


if __name__=='__main__':main()
