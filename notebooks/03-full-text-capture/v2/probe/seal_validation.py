"""Seal passing checks and hashes for one local candidate. Does not publish or commit."""
from pathlib import Path
import hashlib,json,datetime as dt,subprocess
root=Path(__file__).resolve().parents[2];repo=root.parents[1]
run=Path(json.loads((root/'data/requirements-v2/latest.json').read_text())['path']);out=run/'verification'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(1048576),b''):h.update(block)
 return h.hexdigest()
manifest=json.loads((run/'manifest.json').read_text());assert manifest['status']=='complete'
assert all(c['passed'] for c in manifest['checks'])
assert all(c['passed'] for c in manifest['source_integrity_checks'])
reports={name:json.loads((out/name).read_text()) for name in ['verification.json','client-sql-verification.json','ui-verification.json','governance-verification.json','source-access-verification.json','detail-embed-publisher.json','detail-embed-licences.json','detail-embed-taverne.json','latest-redirect-verification.json']}
assert all(c['passed'] for c in reports.values())
for name,expected in manifest['code_hashes'].items():
 p=root/'v2'/name
 if p.exists():assert sha(p)==expected,'Built code has changed: '+name
assert sha(root/'static-v2.1.html')==manifest['html_sha256'],'HTML changed after build'
assert sha(root/'STORYBOARD-v2.1.md')==manifest['code_hashes']['STORYBOARD-v2.1.md']
assert (root/'STORYBOARD.md').read_bytes()==(root/'STORYBOARD-v2.1.md').read_bytes(),'Current storyboard is not aligned with v2.1'
# Guard immutable versioned history; current release pointers may advance.
protected=['static-v1.1.html','STORYBOARD-v1.1.md','static-v2.0.html','STORYBOARD-v2.0.md']
protected_hashes={}
for name in protected:
 relative=str((root/name).relative_to(repo));head=subprocess.check_output(['git','show','HEAD:'+relative],cwd=repo);assert hashlib.sha256(head).hexdigest()==sha(root/name),name+' differs from committed v1.1';protected_hashes[name]=sha(root/name)
report={'passed':True,'sealed_at_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'run_id':run.name,'build_attempt_id':manifest['build_attempt_id'],'source_snapshot':manifest['source_snapshot_id'],'baseline_database_sha256':manifest['parent_database_sha256'],'html_sha256':manifest['html_sha256'],'standalone_html_sha256':sha(repo/'exports/DURF_Theme3_Dashboard_v2.1.html'),'storyboard_sha256':sha(root/'STORYBOARD-v2.1.md'),'protected_v1_1_artifacts_unchanged':protected_hashes,'source_input_checks':len(manifest['source_integrity_checks']),'build_invariants':len(manifest['checks']),'verification_reports':reports,'validation_code_sha256':sha(Path(__file__)),'artifact_hashes':{str(p.relative_to(run)):sha(p) for p in sorted(out.iterdir()) if p.is_file() and p.name!='validation-manifest.json'}}
(out/'validation-manifest.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'passed':True,'run_id':run.name,'source_input_checks':report['source_input_checks'],'build_invariants':report['build_invariants'],'client_sql_checks':reports['client-sql-verification.json']['client_sql_reconciliations'],'dom_checks':len(reports['ui-verification.json']['checks']),'published_v1_1_unchanged':True},indent=2))
