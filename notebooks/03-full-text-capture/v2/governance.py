"""Versioned metric contracts, immutable build ledger and controlled comparisons."""
from pathlib import Path
import argparse,copy,datetime as dt,hashlib,json
HERE=Path(__file__).resolve().parent
GOV=HERE/'governance'

def digest(value):
 return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def read(path):return json.loads(Path(path).read_text())
def write(path,value):Path(path).write_text(json.dumps(value,indent=2,ensure_ascii=False,default=str)+'\n')
def semantic(metric,queries):
 keys=['id','version','meaning','counting_unit','source_fields','rules','missing_values','scope','numerator','denominator','kind','category_column','exclude_categories']
 fields={k:metric[k] for k in keys if k in metric}
 refs={metric['sql_query'],metric['numerator']['query']}
 if metric['denominator']:refs.add(metric['denominator']['query'])
 return {'contract':fields,'sql':{k:queries[k]['sql'] for k in sorted(refs)}}
def rule_semantics():
 policy=read(HERE/'policy.json')
 for key in ['source_snapshot_id','source_run','source_harvest_month','decisions_confirmed_on','confirmed_by_user']:policy.pop(key,None)
 return {'stages_sha256':hashlib.sha256((HERE/'stages.sql').read_bytes()).hexdigest(),'client_model_sha256':hashlib.sha256((HERE/'model.js').read_bytes()).hexdigest(),'policy':policy,'partners':read(HERE/'partners.json'),'source_access_filter':read(GOV/'source-access-filter.json')}
def check_rule_lock(inputs=None):
 rules=read(GOV/'ruleset.json');key=rules['id']+'@'+rules['version'];fingerprint=digest(inputs if inputs is not None else rule_semantics())
 assert read(GOV/'rules-lock.json').get(key)==fingerprint,'Transformation rules changed without a ruleset version/lock change: '+key
 return fingerprint
def contracts(queries,register=None,decisions=None,locks=None):
 register=register or read(GOV/'metric-register.json');decisions=decisions or read(GOV/'decisions.json');locks=locks if locks is not None else read(GOV/'metric-lock.json')
 by_decision={d['id']:d for d in decisions['decisions']};seen=set();hashes={}
 for m in register['metrics']:
  key=m['id']+'@'+m['version'];assert key not in seen,'Duplicate contract '+key;seen.add(key)
  for field in ['name','meaning','counting_unit','source_fields','rules','scope','missing_values','limitations','owner','decision_status','decision_id','validation','effective_from']:assert m.get(field),'Missing '+field+' for '+key
  decision=by_decision[m['decision_id']];assert decision['status']==m['decision_status'],'Decision status mismatch for '+key
  if m['decision_status']=='confirmed':assert decision.get('agreed_by'),'Confirmed definition lacks recorded agreement'
  if m['decision_status']=='provisional':assert decision.get('agreed_by') is None,'Provisional definition cannot claim approval'
  fingerprint=digest(semantic(m,queries));hashes[key]=fingerprint
  assert locks.get(key)==fingerprint,'Metric definition changed without a new ID/version and lock entry: '+key
 for ids in register['sections'].values():assert set(ids)<=set(m['id'] for m in register['metrics'])
 return {'rule_semantics_sha256':check_rule_lock(),'source_access_filter':read(GOV/'source-access-filter.json'),'register':register,'decisions':decisions,'ruleset':read(GOV/'ruleset.json'),'semantic_hashes':hashes,'register_sha256':digest(register),'decisions_sha256':digest(decisions)}
def add_locks(queries):
 path=GOV/'metric-lock.json';locks=read(path) if path.exists() else {}
 for m in read(GOV/'metric-register.json')['metrics']:
  key=m['id']+'@'+m['version'];value=digest(semantic(m,queries))
  assert key not in locks or locks[key]==value,'Cannot replace existing semantic lock '+key+'; use a new version/ID'
  locks[key]=value
 write(path,locks)
 rule_path=GOV/'rules-lock.json';rule_locks=read(rule_path) if rule_path.exists() else {};rules=read(GOV/'ruleset.json');key=rules['id']+'@'+rules['version'];value=digest(rule_semantics());assert key not in rule_locks or rule_locks[key]==value,'Cannot replace existing transformation rule lock '+key;rule_locks[key]=value;write(rule_path,rule_locks);return len(locks)
def quote(v):return "'"+str(v).replace("'","''")+"'"
def where(scope):
 terms=[]
 for col,key in [('repository','repositories'),('publication_type','types')]:terms.append(col+' IN ('+','.join(map(quote,scope[key]))+')' if scope[key] else 'FALSE')
 terms.append('(year BETWEEN '+str(int(scope['from']))+' AND '+str(int(scope['to']))+(' OR year IS NULL' if scope.get('unknown_year') else '')+')')
 base=' AND '.join(terms);codes=scope.get('record_access',[0,1,2,4,8]);return base if len(codes)==len(read(GOV/'source-access-filter.json')['choices']) else base+' AND '+('publication_key IN (SELECT publication_key FROM v2_memberships WHERE '+base+' AND access_bit IN ('+','.join(str(int(v)) for v in codes)+'))' if codes else 'FALSE')
def scope_for(c,case):
 condition=' WHERE durf_partner' if case=='durf_partners' else ''
 return {'preset':case,'preset_version':'1.0.0','repositories':[r[0] for r in c.execute('SELECT repository FROM v2_institution_rules'+condition+' ORDER BY repository').fetchall()],'types':[r[0] for r in c.execute('SELECT DISTINCT publication_type FROM v2_memberships ORDER BY publication_type').fetchall()],'from':2021,'to':2025,'unknown_year':False,'file_access':'any','taverne':'any','record_access':[0,1,2,4,8],'record_access_mode':'publication_cohort'}
def run_queries(c,queries,scope):
 out={}
 for key,m in queries.items():
  sql=m['sql'].replace('$WHERE',where(scope)).replace('$ACCESS_TYPES',','.join(str(int(v)) for v in scope.get('record_access',[0,1,2,4,8])) or 'NULL');cur=c.execute(sql);out[key]={'columns':[v[0] for v in cur.description],'rows':[list(r) for r in cur.fetchall()],'sql':sql}
 return out
def operand(results,spec):
 q=results[spec['query']];rows=[dict(zip(q['columns'],r)) for r in q['rows']]
 if spec.get('match'):rows=[r for r in rows if all(r.get(k)==v for k,v in spec['match'].items())];return sum(r[spec['column']] for r in rows)
 assert len(rows)==1,'Expected scalar result: '+spec['query'];return rows[0][spec['column']]
def metric_values(register,results):
 out={}
 for m in register['metrics']:
  kind=m.get('kind','scalar');item={'metric_id':m['id'],'metric_version':m['version'],'unit':m['counting_unit'],'decision_status':m['decision_status'],'numerator_definition':m['numerator']['meaning'],'denominator_definition':m['denominator']['meaning'] if m['denominator'] else None}
  if kind=='scalar':
   n=operand(results,m['numerator']);d=operand(results,m['denominator']) if m['denominator'] else None;item.update(numerator=n,denominator=d,value=n/d if d else (None if m['denominator'] else n))
  else:
   q=results[m['sql_query']];groups=[]
   for row in q['rows']:
    r=dict(zip(q['columns'],row));category=r[m['category_column']]
    if category in m.get('exclude_categories',[]):continue
    n=r[m['numerator']['column']];den=m['denominator'];d=(r[den['column']] if kind=='grouped_ratio' else operand(results,den)) if den else None
    groups.append({'category':category,'numerator':n,'denominator':d,'value':n/d if d else (None if den else n)})
   item['groups']=groups
  out[m['id']]=item
 return out
def evaluate(c,bundle,scope):return metric_values(bundle['register'],run_queries(c,bundle['queries'],scope))
def open_database(bundle):
 import duckdb
 c=duckdb.connect(bundle['database'],read_only=True);c.execute('ATTACH '+quote(bundle['baseline_database'])+' AS baseline (READ_ONLY)');return c
def common_scope(a,b):
 return {**b,'record_access':sorted(set(a.get('record_access',[0,1,2,4,8]))&set(b.get('record_access',[0,1,2,4,8]))),'preset':'common_scope','repositories':sorted(set(a['repositories'])&set(b['repositories'])),'types':sorted(set(a['types'])&set(b['types'])),'from':max(a['from'],b['from']),'to':min(a['to'],b['to']),'unknown_year':a['unknown_year'] and b['unknown_year']}
def compare(before,after,connections=None):
 connections=connections or {};cache={}
 report={'before_build':before['build_attempt_id'],'after_build':after['build_attempt_id'],'data_changed':before['dataset_fingerprint']!=after['dataset_fingerprint'],'fact_rules_compatible':before['fact_rules_fingerprint']==after['fact_rules_fingerprint'],'runtime_changed':None if not before.get('runtime') or not after.get('runtime') else before['runtime']!=after['runtime'],'note':'Replays use the current runtime; a runtime change requires review. Differences are changes in recorded evidence, not proof of actual deposits or preservation progress.','selections':{}}
 for case,new in after['selections'].items():
  old=before['selections'][case];a,b=old['scope'],new['scope'];shared=common_scope(a,b)
  result={'coverage_added':sorted(set(b['repositories'])-set(a['repositories'])),'coverage_removed':sorted(set(a['repositories'])-set(b['repositories'])),'types_added':sorted(set(b['types'])-set(a['types'])),'types_removed':sorted(set(a['types'])-set(b['types'])),'before_scope':a,'after_scope':b,'common_scope':shared,'comparisons':[]}
  if shared['from']>shared['to']:result['unavailable']='No common publication-year interval';report['selections'][case]=result;continue
  # Replaying old aggregation on new facts is valid only when fact-building rules match.
  # Otherwise an old-rules fact rebuild is needed; do not misattribute changed facts to data.
  if not report['fact_rules_compatible']:
   result['unavailable']='Fact rules changed: rebuild both snapshots with both retained fact definitions before attributing changes.';report['selections'][case]=result;continue
  cells={};errors={}
  for data_name,data in [('old_data',before),('new_data',after)]:
   borrowed=(data['database'],data['baseline_database']) in connections
   try:c=connections[(data['database'],data['baseline_database'])] if borrowed else open_database(data)
   except Exception as e:errors[data_name]=str(e);continue
   try:
    for rule_name,rules in [('old_rules',before),('new_rules',after)]:
     key=data_name+'_'+rule_name
     try:
      cache_key=(data['dataset_fingerprint'],data['fact_rules_fingerprint'],digest(rules['queries']),digest(rules['register']),digest(shared))
      if cache_key not in cache:cache[cache_key]=evaluate(c,rules,shared)
      cells[key]=cache[cache_key]
     except Exception as e:errors[key]=str(e)
   finally:
    if not borrowed:c.close()
  result['matrix']=cells;result['unavailable_cells']=errors
  for id,new_metric in new['metrics'].items():
   old_metric=old['metrics'].get(id);row={'metric_id':id,'before_version':old_metric['metric_version'] if old_metric else None,'after_version':new_metric['metric_version']}
   for label,key1,key2 in [('data_effect','old_data_old_rules','new_data_old_rules'),('rule_effect_on_old_data','old_data_old_rules','old_data_new_rules'),('rule_effect_on_new_data','new_data_old_rules','new_data_new_rules')]:
    p=cells.get(key1,{}).get(id);q=cells.get(key2,{}).get(id)
    if p and q and 'value' in p and 'value' in q and p['value'] is not None and q['value'] is not None:row[label]={'before':p,'after':q,'value_difference':q['value']-p['value']}
   result['comparisons'].append(row)
  report['selections'][case]=result
 return report

def register_markdown(register):
 lines=['# Theme 3 metric register','', 'Generated from the machine-readable register. Definitions marked provisional have no separately recorded user approval.','', '| Metric ID / version | Meaning | Numerator | Denominator | Decision |','| --- | --- | --- | --- | --- |']
 for m in register['metrics']:lines.append('| '+m['id']+' / '+m['version']+' | '+m['meaning']+' | '+m['numerator']['meaning']+' | '+(m['denominator']['meaning'] if m['denominator'] else 'Count; no denominator')+' | '+m['decision_status']+' ('+m['decision_id']+') |')
 return '\n'.join(lines)+'\n'
def comparison_markdown(report,bundle):
 lines=['# Theme 3 data and rule change report','', 'Build: '+bundle['build_attempt_id']+'. Data snapshot: '+str(bundle['source_snapshot_id'])+'. Ruleset: '+bundle['ruleset']['id']+' '+bundle['ruleset']['version']+'.','', '## Current scope and denominators','', '| Scope | Metric | Numerator | Denominator | Value | Decision |','| --- | --- | ---: | ---: | ---: | --- |']
 ids=['institutional_pdf_coverage','institutional_pdf_gap','multi_repository_pdf_share','taverne_marker_share_legacy_pdf','taverne_marker_share_pdf','open_taverne_share_pdf','open_taverne_share_all','source_access_multiple_report_share','source_access_cross_institution_share','source_access_within_institution_share']
 for case,s in bundle['selections'].items():
  for id in ids:
   m=s['metrics'][id];v='—' if m['value'] is None else f"{100*m['value']:.1f}%";lines.append(f"| {case} | {id} | {m['numerator']:,} | {m['denominator']:,} | {v} | {m['decision_status']} |")
 if report is None:lines+=['','## First governed baseline','', 'No prior governed ledger exists. This initializes history without pretending earlier builds had this register. The separately named historical v1.1 Taverne measure above is reconstructed from its retained definition. Differences between those metric IDs are definition differences, not data changes.']
 else:
  lines+=['','## Before / after on common selections','', 'Data changed: '+str(report['data_changed'])+'. Fact rules compatible: '+str(report['fact_rules_compatible'])+'.','', '| Scope | Metric | Data effect | Rule effect on new data |','| --- | --- | --- | --- |']
  for case,s in report['selections'].items():
   if s.get('unavailable'):lines.append('| '+case+' | Unavailable | '+s['unavailable']+' | — |');continue
   for row in s['comparisons']:
    if row['metric_id'] not in ids:continue
    def delta(k):return f"{100*row[k]['value_difference']:+.3f} percentage points" if k in row else 'Not comparable / unavailable'
    lines.append('| '+case+' | '+row['metric_id']+' | '+delta('data_effect')+' | '+delta('rule_effect_on_new_data')+' |')
   lines+=['',case+' coverage added: '+(', '.join(s['coverage_added']) or 'none')+'; removed: '+(', '.join(s['coverage_removed']) or 'none')+'.']
 lines+=['','A zero data effect means unchanged observed inputs under the same retained rules and common selection. It is not a validation of source completeness. Empty denominators have no percentage. Changes of metric ID, denominator or counting unit must not be joined into a continuous trend.','', 'Full four-cell results, exact selections, contract versions, SQL and code/source hashes are retained in the governed build ledger.']
 return '\n'.join(lines)+'\n'
def capture(c,run,manifest,queries,metadata):
 run=Path(run).resolve();folder=run/'governance-history'/manifest['build_attempt_id'];folder.mkdir(parents=True,exist_ok=False)
 history=run/'governance-history';previous=sorted(p for p in history.iterdir() if p.is_dir() and p!=folder and (p/'ledger.json').exists())
 pointer=HERE.parent/'data/requirements-v2/latest-governance.json'
 previous_bundle=read(read(pointer)['ledger']) if pointer.exists() else (read(previous[-1]/'ledger.json') if previous else None)
 dataset={'snapshot':manifest['source_snapshot_id'],'raw_input_hashes':{x['name']:x['actual_sha256'] for x in manifest['source_integrity_checks'] if x['name'] in ['bronze','authors','publishers']}}
 # Snapshot-specific payload/file hashes do not define the transformation rules.
 aliases=read(Path(manifest['parent_database']).parent/'hosts.json')
 fact_rules={'stages':manifest['code_hashes']['stages.sql'],'matching':manifest['matching_definition'],'pdf_policy':aliases,'partner_map':manifest['code_hashes']['partners.json'],'source_projection_and_matching_sql':{x['name']:x['sql_sha256'] for x in read(Path(manifest['parent_database']).parent/'manifest.json')['stages']}}
 bundle={**metadata,'queries':queries,'runtime':manifest.get('runtime'),'build_attempt_id':manifest['build_attempt_id'],'run_id':manifest['run_id'],'source_snapshot_id':manifest['source_snapshot_id'],'database':str(run/'metrics.duckdb'),'baseline_database':manifest['parent_database'],'dataset_fingerprint':digest(dataset),'fact_rules_fingerprint':digest(fact_rules),'code_hashes':manifest['code_hashes'],'selections':{}}
 for case in ['durf_partners']:
  scope=scope_for(c,case);bundle['selections'][case]={'scope':scope,'metrics':evaluate(c,bundle,scope)}
 # A read-only second connection can inspect materialised facts after the builder commits.
 c.execute('CHECKPOINT')
 comparison=compare(previous_bundle,bundle,{(bundle['database'],bundle['baseline_database']):c}) if previous_bundle else None
 write(folder/'ledger.json',bundle);write(folder/'comparison.json',comparison);write(folder/'metric-register.json',metadata['register']);write(folder/'decisions.json',metadata['decisions'])
 (folder/'comparison.md').write_text(comparison_markdown(comparison,bundle));(folder/'metric-register.md').write_text(register_markdown(metadata['register']))
 manifest['governance']={'ledger':str(folder.relative_to(run))+'/ledger.json','ledger_sha256':digest(bundle),'comparison':str(folder.relative_to(run))+'/comparison.json','register_version':metadata['register']['register_version'],'ruleset_version':metadata['ruleset']['version'],'provisional_metrics':[m['id'] for m in metadata['register']['metrics'] if m['decision_status']=='provisional'],'definition_approval_is_separate_from_validation':True}
 return bundle,comparison,folder

def main():
 p=argparse.ArgumentParser();sub=p.add_subparsers(dest='command',required=True);sub.add_parser('lock');v=sub.add_parser('validate');cmp=sub.add_parser('compare');cmp.add_argument('--before',type=Path,required=True);cmp.add_argument('--after',type=Path,required=True);cmp.add_argument('--output',type=Path,required=True);args=p.parse_args()
 from make_registry import registry
 if args.command=='lock':print('Semantic locks:',add_locks(registry()))
 elif args.command=='validate':print('Validated metric contracts:',len(contracts(registry())['register']['metrics']))
 else:
  before=read(args.before);after=read(args.after);report=compare(before,after);write(args.output,report);args.output.with_suffix('.md').write_text(comparison_markdown(report,after));print(args.output)
if __name__=='__main__':main()
