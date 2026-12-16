"""Read-only source capability inventory. Does not choose v2 business definitions."""
from pathlib import Path
import argparse,datetime as dt,json,hashlib,duckdb
ROOT=Path(__file__).resolve().parents[2]
def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for block in iter(lambda:f.read(1048576),b''):h.update(block)
 return h.hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--parent-run',type=Path);args=p.parse_args();parent=args.parent_run or Path(json.loads((ROOT/'data/latest-publications.json').read_text())['path']);manifest=json.loads((parent/'manifest.json').read_text());stamp=dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ');out=ROOT/'data/requirements-v2/inventories'/stamp;out.mkdir(parents=True)
 (out/'manifest.json').write_text(json.dumps({'status':'running','parent_run':str(parent),'source_snapshot_id':manifest['source_snapshot_id']},indent=2)+'\n')
 con=duckdb.connect(str(parent/'metrics.duckdb'),read_only=True)
 queries={
 'record_grains':'''SELECT 'all retained years' AS scope_label,COUNT(DISTINCT record_key) registered_record_identities,COUNT(DISTINCT publication_key) matched_publications FROM publication_memberships UNION ALL SELECT '2021-2025; all available sources',COUNT(DISTINCT record_key),COUNT(DISTINCT publication_key) FROM publication_memberships WHERE year BETWEEN 2021 AND 2025''',
 'repositories':'''SELECT repository,min(institution) institution,COUNT(DISTINCT record_key) registered_record_identities,COUNT(DISTINCT publication_key) publications FROM publication_memberships WHERE year BETWEEN 2021 AND 2025 GROUP BY repository ORDER BY institution''',
 'file_access_raw':'''SELECT file_access,hosting,COUNT(DISTINCT (record_key,file_ordinal)) file_entries FROM input_files WHERE year BETWEEN 2021 AND 2025 GROUP BY ALL ORDER BY file_entries DESC''',
 'file_versions_raw':'''SELECT json_extract(source_file_json,'$."cerif:Type"') supplied_file_types,COUNT(DISTINCT (record_key,file_ordinal)) file_entries FROM input_files WHERE year BETWEEN 2021 AND 2025 GROUP BY supplied_file_types ORDER BY file_entries DESC''',
 'file_formats':'''SELECT mime,format,extension,hosting,COUNT(DISTINCT (record_key,file_ordinal)) file_entries FROM input_files WHERE year BETWEEN 2021 AND 2025 GROUP BY ALL ORDER BY file_entries DESC''',
 'file_licences_raw':'''SELECT file_licences,file_access,COUNT(DISTINCT (record_key,file_ordinal)) file_entries FROM input_files WHERE year BETWEEN 2021 AND 2025 GROUP BY ALL ORDER BY file_entries DESC''',
 'source_record_dates':'''SELECT min(datestamp) earliest_record_datestamp,max(datestamp) latest_record_datestamp FROM input_records''',
 }
 checks={
 'one_membership_per_registered_record':'''SELECT COUNT(*)-COUNT(DISTINCT record_key) violations FROM publication_memberships''',
 'one_file_entry_per_record_ordinal':'''SELECT COUNT(*)-COUNT(DISTINCT (record_key,file_ordinal)) violations FROM input_files''',
 'all_files_have_registered_records':'''SELECT COUNT(*) violations FROM input_files f ANTI JOIN publication_memberships r USING(record_key)''',
 'all_memberships_resolve_to_a_publication':'''SELECT COUNT(*) violations FROM publication_memberships WHERE publication_key IS NULL OR publication_id IS NULL''',
 'record_source_identity_unique':'''SELECT COUNT(*)-COUNT(DISTINCT record_key) violations FROM input_records''',
 'publisher_source_identity_unique':'''SELECT COUNT(*)-COUNT(DISTINCT record_key) violations FROM publisher_records''',
 }
 results={};statuses=[]
 for name,query in {**queries,**checks}.items():
  (out/(name+'.sql')).write_text(query+';\n')
  try:cur=con.execute(query)
  except Exception as error:
   (out/'manifest.json').write_text(json.dumps({'status':'failed','failed_query':name,'error':str(error),'parent_run':str(parent)},indent=2)+'\n');raise
  columns=[r[0] for r in cur.description];rows=cur.fetchall();result={'columns':columns,'rows':rows};(out/(name+'.json')).write_text(json.dumps(result,indent=2,default=str)+'\n');results[name]=result
  if name in checks:statuses.append({'name':name,'passed':rows[0][0]==0,'violations':rows[0][0]})
 result={'status':'complete' if all(c['passed'] for c in statuses) else 'failed','purpose':'Source capability inventory; business decisions pending','inventory_id':stamp,'parent_run':str(parent),'source_snapshot_id':manifest['source_snapshot_id'],'source_extracted_at':manifest['extracted_at'],'source_harvest_month_reported_in_proposal':'2026-04; not independently verified as an ingestion timestamp','record_datestamps_are_not_harvest_dates':True,'parent_database_sha256':sha(parent/'metrics.duckdb'),'inventory_code_sha256':sha(Path(__file__)),'checks':statuses,'artifacts':{p.name:sha(p) for p in out.iterdir()},'decisions_pending':['primary_counting_grain','qualifying_archival_file_evidence','reuse_snapshot_or_reharvest']}
 (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');(ROOT/'data/requirements-v2/latest-inventory.json').write_text(json.dumps({'path':str(out),'inventory_id':stamp},indent=2)+'\n');print(json.dumps({'inventory':str(out),'source_snapshot':manifest['source_snapshot_id'],'checks':statuses,'record_grains':results['record_grains']},indent=2))
 if not all(c['passed'] for c in statuses):raise SystemExit('Source grain checks failed; inspect retained SQL/results before proceeding')
if __name__=='__main__':main()
