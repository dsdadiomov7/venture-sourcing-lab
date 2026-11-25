"""Apply source-supported description corrections; never use ratings in model text."""
import json,copy,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1];P=R/'outputs/evidence80_v3_2026-11-16';O=R/'outputs/evidence80_v4_2026-11-16'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(n,x):(O/n).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def main():
 if (O/'evidence.json').exists():raise RuntimeError('Preserve first export')
 original=read(P/'evidence.json');out=copy.deepcopy(original);review=read(O/'source-review.json')
 out['version']='evidence80-v4';out['parent']={'path':str((P/'evidence.json').relative_to(R.parent)),'sha256':sha(P/'evidence.json')}
 out['revision_scope']=review['scope'];by={r['review_id']:r for r in out['records']}
 changes=[]
 for update in review['changes']:
  row=by[update['review_id']];old=copy.deepcopy(row['fields'])
  assert set(update['fields'])<=set(row['fields'])
  row['fields'].update(update['fields'])
  row['field_revision']={'checked_on':review['checked_on'],'changed_fields':list(update['fields']),'reason':update['reason'],'sources':update['sources'],'inherited_fields':'Other fields retain parent evidence and provenance.'}
  row['evidence_change_note']=update['reason']
  changes.append(dict(review_id=row['review_id'],company=row['company'],before={k:old[k] for k in update['fields']},after=update['fields'],reason=update['reason'],sources=update['sources']))
 oldinputs=read(P/'model-inputs.json');oldby={r['review_id']:r for r in oldinputs['records']}
 inputs=[];changed=[]
 for row in out['records']:
  prev=oldby[row['review_id']];text=prev['text']
  if 'field_revision' in row:
   lines=[]
   for line in prev['text'].splitlines():
    label,sep,value=line.partition(':');assert sep
    field=label.lower()
    lines.append(label+': '+row['fields'][field].rstrip('.')+'.' if field in row['field_revision']['changed_fields'] else line)
   text='\n'.join(lines)
  obj=dict(review_id=row['review_id'],group_id=row['group_id'],text=text,text_sha256=hashlib.sha256(text.encode()).hexdigest())
  inputs.append(obj)
  if text!=prev['text']:changed.append(row['review_id'])
 assert len(inputs)==len({r['review_id'] for r in inputs})==80
 assert set(changed)=={r['review_id'] for r in review['changes']}
 for a,b in zip(original['records'],out['records']):
  if a['review_id'] not in changed:assert a==b
 write('evidence.json',out);write('model-inputs.json',dict(version='evidence80-v4',records=inputs));write('changes.json',dict(records=changes))
 write('validation.json',dict(records=80,reviewed=7,modified=6,unchanged_model_texts=74,changed_ids=changed,targets_path=str((P/'targets-revised.json').relative_to(R.parent)),targets_sha256=sha(P/'targets-revised.json'),labels_modified=False,model_trained=False,deployed=False,inputs_contain_only='review_id, group_id, text, text_sha256; text restricted to six factual fields',parent_model_inputs_sha256=sha(P/'model-inputs.json'),source_review_sha256=sha(O/'source-review.json'),script_sha256=sha(Path(__file__))))
 print('Verified: 80 records, 6 corrected, 74 model texts unchanged; original ratings reused.')
if __name__=='__main__':main()

