"""Build an immutable, inspectable v2 candidate from retained snapshot740. No reharvest/push."""
from pathlib import Path
import sys,json,hashlib,datetime as dt,re,gzip,base64,duckdb,zipfile,argparse
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;REPO=ROOT.parents[1]
sys.path.insert(0,str(HERE));from make_registry import registry
from governance import contracts,capture,register_markdown,comparison_markdown

def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk)
 return h.hexdigest()
def dump(p,v):p.write_text(json.dumps(v,indent=2,ensure_ascii=False,default=str)+'\n')
def result(c,q):
 cur=c.execute(q);return {'columns':[x[0] for x in cur.description],'rows':cur.fetchall()}
def literal(s):return "'"+str(s).replace("'","''")+"'"
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--resume-run',type=Path);parser.add_argument('--baseline-run',type=Path,help='Explicit retained source/matching run for a future snapshot');args=parser.parse_args()
 parent=(args.baseline_run or Path(json.loads((ROOT/'data/latest-publications.json').read_text())['path'])).resolve();parent_manifest=json.loads((parent/'manifest.json').read_text());policy=json.loads((HERE/'policy.json').read_text());partners=json.loads((HERE/'partners.json').read_text());assert parent_manifest['definition']==policy['matching_definition'].split(';')[0],'Source matching definition differs; register and rebuild the changed rules explicitly';governed=contracts(registry())
 stamp=dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ');run=args.resume_run if args.resume_run else ROOT/'data/requirements-v2/runs'/stamp
 old_manifest=json.loads((run/'manifest.json').read_text()) if args.resume_run else None
 if old_manifest:
  assert old_manifest['parent_database_sha256']==sha(parent/'metrics.duckdb'),'Parent source changed'
  for name in ['stages.sql','policy.json','partners.json']:assert old_manifest['code_hashes'][name]==sha(HERE/name),'Cannot reuse changed fact definitions: '+name
  dump(run/('manifest-before-'+stamp+'.json'),old_manifest)
 for sub in ['sql','reports','inputs/'+stamp]:(run/sub).mkdir(parents=True,exist_ok=True)
 manifest={'runtime':{'python':sys.version,'duckdb':duckdb.__version__},'git_revision_at_build':__import__('subprocess').check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip(),'git_working_tree_status':__import__('subprocess').check_output(['git','status','--porcelain'],cwd=REPO,text=True).splitlines(),'status':'running','run_id':run.name,'build_attempt_id':stamp,'code_snapshot':'inputs/'+stamp,'dashboard_version':'2.0','source_snapshot_id':parent_manifest['source_snapshot_id'],'source_run':parent.name,'source_extracted_at':parent_manifest['extracted_at'],'source_harvest_month_reported':parent_manifest.get('source_harvest_month_reported','April 2026 (proposal; not independently verified)' if parent_manifest['source_snapshot_id']==740 else 'not supplied'),'matching_definition':'theme3-publications-v9','file_evidence_definition':policy['version'],'parent_database':str(parent/'metrics.duckdb'),'parent_database_sha256':sha(parent/'metrics.duckdb'),'stages':[],'checks':[],'code_hashes':{}}
 for path in [HERE/'build.py',HERE/'make_registry.py',HERE/'stages.sql',HERE/'policy.json',HERE/'partners.json',HERE/'model.js',HERE/'app.js',HERE/'template.html',HERE/'layout.css',HERE/'panels.js',ROOT/'STORYBOARD-v2.0.md',ROOT/'probe/ducklake_queries.py',REPO/'docs/theme-3-v2-data-setup.md',REPO/'docs/theme-3-v2-requirements-traceability.md',HERE/'governance.py',*sorted((HERE/'governance').glob('*.json'))]:
  if path.exists():manifest['code_hashes'][path.name]=sha(path);(run/'inputs'/stamp/path.name).write_bytes(path.read_bytes())
 dump(run/'manifest.json',manifest)
 c=duckdb.connect(str(run/'metrics.duckdb'));c.execute("SET memory_limit='2GB'");c.execute('SET threads=4');attach='ATTACH '+literal(parent/'metrics.duckdb')+' AS baseline (READ_ONLY);';c.execute(attach);(run/'open_audit.sql').write_text(attach+'\n-- Open this run\'s metrics.duckdb, then execute the ATTACH above.\n')
 try:
  (run/'inputs'/stamp/'baseline-manifest.json').write_bytes((parent/'manifest.json').read_bytes())
  manifest['source_manifest_sha256']=sha(parent/'manifest.json')
  manifest['source_integrity_checks']=[]
  for item in parent_manifest['inputs']:
   actual=sha(Path(item['path']));manifest['source_integrity_checks'].append({'name':item['name'],'expected_sha256':item['sha256'],'actual_sha256':actual,'passed':actual==item['sha256']})
  dump(run/'manifest.json',manifest)
  assert all(q['passed'] for q in manifest['source_integrity_checks']),'Retained source checksum mismatch'
  for table in ([] if args.resume_run else ['input_files','publication_memberships','publisher_memberships','publication_summary']):c.execute('CREATE VIEW '+table+' AS SELECT * FROM baseline.'+table)
  repo_rows=c.execute('SELECT repository,min(institution) FROM publication_memberships GROUP BY repository ORDER BY repository').fetchall();partner_by_repo={r:p for p in partners['partners'] for r in p['repositories']}
  rules=[(r,partner_by_repo[r]['id'] if r in partner_by_repo else 'source:'+r,partner_by_repo[r]['name'] if r in partner_by_repo else name,r in partner_by_repo) for r,name in repo_rows]
  
  if not args.resume_run:
   c.execute('CREATE TABLE v2_institution_rules(repository VARCHAR,institution_key VARCHAR,institution_name VARCHAR,durf_partner BOOLEAN)');c.executemany('INSERT INTO v2_institution_rules VALUES (?,?,?,?)',rules)
  rule_sql='CREATE TABLE v2_institution_rules AS SELECT * FROM (VALUES '+','.join('('+','.join([literal(r),literal(k),literal(n),'true' if p else 'false'])+')' for r,k,n,p in rules)+') t(repository,institution_key,institution_name,durf_partner);';(run/'sql/institution_rules.sql').write_text(rule_sql)
  stages=re.split(r'^-- @stage (\w+)\s*$',(HERE/'stages.sql').read_text(),flags=re.M);stage_sql={}
  for name,sql in zip(stages[1::2],stages[2::2]):
   stage_sql[name]=sql.strip();(run/'sql'/(name+'.sql')).write_text(sql)
   if not args.resume_run:c.execute(sql)
   n=c.execute('SELECT COUNT(*) FROM '+name).fetchone()[0];manifest['stages'].append({'name':name,'rows':n,'sql':'sql/'+name+'.sql','sha256':sha(run/'sql'/(name+'.sql'))});dump(run/'manifest.json',manifest);print(name+': '+str(n),flush=True)
  checks={
   'record facts preserve identity and PDF proxy':'''SELECT COUNT(*) FROM v2_record_facts WHERE local_pdf <> (pdf_access_bits>0)''',
   'one fact per registered record':'''SELECT COUNT(*)-COUNT(DISTINCT record_key) FROM v2_record_facts''',
   'open Taverne is a same-file marked institutional PDF subset':'''SELECT COUNT(*) FROM v2_record_facts WHERE linked_open_taverne_pdf AND (NOT linked_taverne_pdf OR NOT local_pdf)''',
   'profile source-record counts reconcile':'''SELECT abs((SELECT SUM(source_records) FROM v2_memberships)-(SELECT COUNT(DISTINCT record_key) FROM v2_record_facts))''',
   'PDF file access and licensing are never silently zero':'''SELECT COUNT(*) FROM v2_record_facts WHERE local_pdf AND (pdf_access_bits=0 OR pdf_licence_bits=0)''',
   'file cube preserves every eligible PDF entry':'''SELECT abs((SELECT SUM(file_entries) FROM v2_file_cube)-(SELECT COUNT(DISTINCT f.file_entry_key) FROM v2_file_facts f JOIN v2_record_facts r USING(record_key) WHERE f.eligible_pdf))''',
   'v1 matching remains unchanged':'''SELECT COUNT(*) FROM v2_record_facts v JOIN baseline.publication_memberships b USING(record_key) WHERE v.publication_key<>b.publication_key''',
  }
  checks['only DURF partner records enter reporting facts']="SELECT COUNT(*) FROM v2_record_facts r JOIN v2_institution_rules h USING(repository) WHERE NOT h.durf_partner"
  for name,q in checks.items():
   violations=c.execute(q).fetchone()[0];manifest['checks'].append({'name':name,'sql':q,'violations':violations,'passed':violations==0})
  assert all(q['passed'] for q in manifest['checks']),manifest['checks']
  repo_rows=c.execute('SELECT repository,min(institution) FROM v2_record_facts GROUP BY repository ORDER BY repository').fetchall();active_repos={r for r,_ in repo_rows};rules=[v for v in rules if v[0] in active_repos]
  repos=[[r,n] for r,n in repo_rows];ri={r:i for i,(r,_) in enumerate(repo_rows)};orgs=c.execute('SELECT institution_key,min(institution_name),bool_or(durf_partner) FROM v2_institution_rules WHERE durf_partner GROUP BY institution_key ORDER BY min(institution_name)').fetchall();oi={r[0]:i for i,r in enumerate(orgs)};types=[r[0] for r in c.execute('SELECT DISTINCT publication_type FROM v2_memberships ORDER BY publication_type').fetchall()];ti={t:i for i,t in enumerate(types)}
  pubs=c.execute("SELECT publisher_group,CASE WHEN bool_or(mapping_basis='exact parent alias') THEN publisher_group ELSE min(publisher_raw) END display FROM baseline.publisher_records WHERE publisher_status='valid' GROUP BY publisher_group ORDER BY publisher_group").fetchall();pi={r[0]:i for i,r in enumerate(pubs)}
  # Keep the existing dense publication IDs. Do not copy raw metadata into a second dataset.
  entities=[[0,0] for _ in range(c.execute('SELECT max(publication_id)+1 FROM baseline.publication_summary').fetchone()[0])]
  for pid,locations,any_pdf in c.execute('SELECT publication_id,pdf_repositories,any_pdf_anywhere FROM v2_partner_publication_evidence').fetchall():entities[pid]=[locations,int(any_pdf)]
  memberships=[[p,ri[r],y,ti[t],a,f,n,nd,pi[g] if status=='valid' else -2 if status=='multiple_publishers' else -1,access,lic] for p,r,y,t,a,f,n,nd,g,status,access,lic in c.execute('SELECT publication_id,repository,year,publication_type,access_bit,flags,source_records,no_doi_records,publisher_group,publisher_status,pdf_access_bits,pdf_licence_bits FROM v2_memberships ORDER BY publication_id,repository,year,publication_type').fetchall()]
  cube=[[p,ri[r],y,ti[t],a,l,v,n,codes] for p,r,y,t,a,l,v,n,codes in c.execute('SELECT * FROM v2_file_cube ORDER BY repository,year,publication_type,file_access_bit,licence_bits,reported_file_version').fetchall()]
  definitions=registry();dump(HERE/'metric-definitions.json',definitions)
  # Reuse the complete v1 source projection/matching CTEs; append the v2 file-fact definitions.
  sys.path.insert(0,str(ROOT/'probe'));from ducklake_queries import prefix as source_prefix
  inherited={stage['name']:(parent/stage['sql']).read_text() for stage in parent_manifest['stages']}
  host_policy=json.loads((parent/'hosts.json').read_text());host_policy['publisher_aliases']=parent_manifest['publisher_aliases']
  baseline_prefix=source_prefix(parent_manifest['parent_sql'],inherited,host_policy)
  prefix=baseline_prefix+',\n'+rule_sql.replace('CREATE TABLE v2_institution_rules AS ','v2_institution_rules AS (').rstrip(';')+')'
  for name,sql in stage_sql.items():
   body=re.sub(r'^CREATE (?:VIEW|TABLE) '+name+r' AS\s*','',sql).rstrip(';');body=re.sub(r'\binput_files\b','files',body);prefix+=',\n'+name+' AS (\n'+body+'\n)'
  (HERE/'governance/reference-baseline-sql.sql').write_text('-- Inspectable reference for matching and PDF rules at this retained source snapshot.\n'+prefix+'\nSELECT * FROM v2_memberships LIMIT 0;\n')
  cases=[('durf_partners',"year BETWEEN 2021 AND 2025 AND repository IN ("+','.join(literal(r) for r,_,_,p in rules if p)+')')]
  for case,where in cases:
   for name,item in definitions.items():
    q=item['sql'].replace('$WHERE',where).replace('$ACCESS_TYPES','0,1,2,4,8');(run/'reports'/(case+'-'+name+'.sql')).write_text(q);dump(run/'reports'/(case+'-'+name+'.json'),result(c,q))
  coverage=[]
  for p in partners['partners']:
   supplied=[ri[r] for r in p['repositories'] if r in ri];coverage.append({**p,'repository_ids':supplied,'state':'represented' if supplied else p['expected']})
  source_dates=result(c,'SELECT min(datestamp),max(datestamp) FROM baseline.input_records');dump(run/'reports/source-record-datestamps.json',source_dates)
  bundle,comparison,governance_folder=capture(c,run,manifest,definitions,governed)
  (REPO/'docs/theme-3-metric-register.md').write_text(register_markdown(governed['register']))
  (REPO/'docs/theme-3-metric-change-report.md').write_text(comparison_markdown(comparison,bundle))
  manifest['status']='complete';manifest['metric_registry_sha256']=sha(HERE/'metric-definitions.json');manifest['stage_outputs']='Inspect retained views/tables in metrics.duckdb after open_audit.sql; no raw source recopied';dump(run/'manifest.json',manifest)
  data={'schema_version':5,'governance':{**governed,'ledger':manifest['governance']},'definition':policy['version'],'release':{'version':'2.0','status':'local candidate','date':'2026-12-16'},'policy':{k:v for k,v in policy.items() if k not in ['source_snapshot_id','source_run','source_harvest_month']},'meta':manifest,'repositories':repos,'organisations':orgs,'repo_organisation':[oi[k] for _,k,_,_ in rules],'partner_repositories':[ri[r] for r,_,_,p in rules if p],'partner_coverage':coverage,'types':types,'publishers':pubs,'entities':entities,'memberships':memberships,'file_cube':cube,'metrics':definitions,'ducklake_prefix':prefix,'stage_sql':stage_sql}
  raw=json.dumps(data,separators=(',',':'),ensure_ascii=False,default=str).encode();packed=gzip.compress(raw,mtime=0);(run/'dashboard.json.gz').write_bytes(packed)
  if (HERE/'template.html').exists():
   html=(HERE/'template.html').read_text().replace('__LAYOUT_CSS__',(HERE/'layout.css').read_text()).replace('__DASHBOARD_GZIP__',base64.b64encode(packed).decode()).replace('__MODEL_JS__',(HERE/'model.js').read_text()).replace('__PANELS_JS__',(HERE/'panels.js').read_text()).replace('__APP_JS__',(HERE/'app.js').read_text());assert '__DASHBOARD_' not in html
   (ROOT/'static-v2.0.html').write_text(html);(run/'dashboard.html').write_text(html);manifest['html_sha256']=sha(ROOT/'static-v2.0.html');dump(run/'manifest.json',manifest)
   standalone=html;design=REPO.parent/'durf-design-system'
   for name in ['lib/oat.min.css','durf.css']:standalone=standalone.replace('<link rel="stylesheet" href="https://durf-project.github.io/durf-design-system/'+name+'">','<style>'+(design/name).read_text()+'</style>')
   for name in ['durf-nav.js','lib/oat.min.js']:standalone=standalone.replace('<script src="https://durf-project.github.io/durf-design-system/'+name+'"></script>','<script>'+(design/name).read_text().replace('</script','<\\/script')+'</script>')
   out=REPO/'exports/DURF_Theme3_Dashboard_v2.0.html';out.write_text(standalone)
  dump(ROOT/'data/requirements-v2/latest-governance.json',{'ledger':str(governance_folder/'ledger.json'),'build_attempt_id':stamp,'run_id':run.name})
  dump(ROOT/'data/requirements-v2/latest.json',{'path':str(run),'run_id':run.name,'build_attempt_id':stamp,'code_snapshot':'inputs/'+stamp,'version':'2.0','source_snapshot':740});print('Candidate run: '+str(run));print('Payload compressed bytes: '+str(len(packed)))
 except Exception as e:
  manifest.update(status='failed',error=str(e));dump(run/'manifest.json',manifest);raise
 finally:c.close()
if __name__=='__main__':main()
