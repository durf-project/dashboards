"""Independent governance fixtures: definitions, approvals and refresh attribution."""
import copy,json,sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import duckdb
from governance import contracts,compare,metric_values,run_queries,digest,rule_semantics,check_rule_lock
from make_registry import registry

def main():
 q=registry();meta=contracts(q);checks=[]
 changed=copy.deepcopy(meta['register']);changed['metrics'][1]['denominator']['meaning']='Only PDF-bearing publications'
 try:contracts(q,register=changed)
 except AssertionError:checks.append('unchanged metric version rejects denominator/meaning mutation')
 else:raise AssertionError('Changed denominator accepted silently')
 approval=copy.deepcopy(meta['decisions']);next(d for d in approval['decisions'] if d['id']=='D004')['agreed_by']='Invented approval'
 try:contracts(q,decisions=approval)
 except AssertionError:checks.append('provisional implementation cannot claim approval')
 else:raise AssertionError('Approval invented')
 changed_rules=rule_semantics();changed_rules['policy']['copy_proxy']='Any external URL'
 try:check_rule_lock(changed_rules)
 except AssertionError:checks.append('unchanged ruleset rejects a changed PDF/matching transformation')
 else:raise AssertionError('Changed transformation accepted silently')
 with tempfile.TemporaryDirectory() as tmp:
  tmp=Path(tmp);baseline=tmp/'baseline.duckdb';duckdb.connect(str(baseline)).close()
  def make(name,rows):
   p=tmp/(name+'.duckdb');c=duckdb.connect(str(p));c.execute('CREATE TABLE v2_memberships(publication_key VARCHAR,flags INTEGER,pdf_access_bits INTEGER,pdf_licence_bits INTEGER,pdf_repositories INTEGER,repository VARCHAR,year INTEGER,publication_type VARCHAR,institution_key VARCHAR,publisher_status VARCHAR,publisher_group VARCHAR,access_bit INTEGER)')
   c.executemany('INSERT INTO v2_memberships VALUES (?,?,?,?,?,?,?,?,?,?,?,?)',rows)
   c.execute('CREATE VIEW v2_record_facts AS SELECT *,publication_key record_key FROM v2_memberships');c.execute("CREATE VIEW v2_file_facts AS SELECT publication_key record_key,publication_key file_entry_key,pdf_access_bits file_access_bit,(flags&1<>0) eligible_pdf,['cc_by']::VARCHAR[] licence_codes FROM v2_memberships")
   scope={'repositories':sorted(set(r[5] for r in rows)),'types':['Article'],'from':2021,'to':2025,'unknown_year':False,'preset':'all_sources'}
   b={**copy.deepcopy(meta),'queries':copy.deepcopy(q),'database':str(p),'baseline_database':str(baseline),'build_attempt_id':name,'dataset_fingerprint':name,'fact_rules_fingerprint':'facts-v1','source_snapshot_id':1,'selections':{'all_sources':{'scope':scope,'metrics':metric_values(meta['register'],run_queries(c,q,scope))}}};c.close();return b
  def row(id,flags,repo='repo-a'):return (id,flags,1 if flags&1 else 0,1 if flags&1 else 0,1 if flags&1 else 0,repo,2021,'Article',repo,'valid','Publisher',1 if flags&1 else 0)
  old=make('old',[row('a',1|2048|4096),row('b',0)])
  new=make('new',[row('a',1|2048|4096),row('b',0),row('c',1),row('d',1,'repo-added')])
  result=compare(old,new);s=result['selections']['all_sources'];gap=next(r for r in s['comparisons'] if r['metric_id']=='institutional_pdf_coverage')
  assert abs(gap['data_effect']['value_difference']-1/6)<1e-10;assert s['coverage_added']==['repo-added'];assert s['common_scope']['repositories']==['repo-a'];checks.append('data effect holds rules and institution/year/type scope fixed')
  changed=copy.deepcopy(new);changed['queries']['overview']['sql']=changed['queries']['overview']['sql'].replace('FILTER(WHERE flags&1<>0) with_pdf','FILTER(WHERE flags&4096<>0) with_pdf');next(m for m in changed['register']['metrics'] if m['id']=='institutional_pdf_coverage')['version']='2.0.0'
  result=compare(old,changed);r=next(r for r in result['selections']['all_sources']['comparisons'] if r['metric_id']=='institutional_pdf_coverage');assert abs(r['data_effect']['value_difference']-1/6)<1e-10;assert abs(r['rule_effect_on_new_data']['value_difference']+1/3)<1e-10;checks.append('four-cell comparison separates changed data from changed aggregation')
  incompatible=copy.deepcopy(new);incompatible['fact_rules_fingerprint']='facts-v2';result=compare(old,incompatible);assert 'unavailable' in result['selections']['all_sources'];checks.append('changed fact transformations require explicit rebuild, never false attribution')
  bad=copy.deepcopy(new);bad['queries']['overview']['sql']=bad['queries']['overview']['sql'].replace('bit_or(flags)','bit_or(nonexistent_field)');result=compare(old,bad);assert result['selections']['all_sources']['unavailable_cells'];checks.append('missing source fields produce unavailable comparison cells')
  c=duckdb.connect(new['database']);empty={**new['selections']['all_sources']['scope'],'repositories':[]};values=metric_values(meta['register'],run_queries(c,q,empty));assert values['institutional_pdf_coverage']['value'] is None;c.close();checks.append('empty denominator remains null, not zero percent')
  same=compare(old,old);r=next(r for r in same['selections']['all_sources']['comparisons'] if r['metric_id']=='institutional_pdf_gap');assert not same['data_changed'];assert r['data_effect']['value_difference']==0;checks.append('same data and same rules give zero change')
 report={'passed':True,'checks':checks,'duckdb_version':duckdb.__version__};print(json.dumps(report,indent=2))
 if len(sys.argv)>1:Path(sys.argv[1]).write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
