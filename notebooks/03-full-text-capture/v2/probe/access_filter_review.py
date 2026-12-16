"""Read-only comparison of both access-filter interpretations before choosing one."""
from pathlib import Path
import json,datetime as dt,hashlib,duckdb
root=Path(__file__).resolve().parents[2]
parent=Path(json.loads((root/'data/latest-publications.json').read_text())['path']);c=duckdb.connect(str(parent/'metrics.duckdb'),read_only=True)
stamp=dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ');out=root/'data/requirements-v2/inventories'/('access-filter-'+stamp);out.mkdir(parents=True)
repos=[r for p in json.loads((root/'v2/partners.json').read_text())['partners'] for r in p['repositories']]
where="year BETWEEN 2021 AND 2025 AND repository IN ("+','.join("'"+r.replace("'","''")+"'" for r in repos)+')'
results={}
for name,condition in [('publication_cohort','publication_key IN (SELECT publication_key FROM scope_records WHERE access_bit=1)'),('matching_records_only','access_bit=1')]:
 sql='WITH scope_records AS (SELECT * FROM publication_memberships WHERE '+where+'), pubs AS (SELECT publication_key,bool_or(local_pdf) pdf FROM scope_records WHERE '+condition+' GROUP BY publication_key) SELECT COUNT(DISTINCT publication_key) publications,COUNT(DISTINCT publication_key) FILTER(WHERE pdf) with_pdf,COUNT(DISTINCT publication_key) FILTER(WHERE NOT pdf) no_pdf FROM pubs;'
 cur=c.execute(sql);result={'columns':[r[0] for r in cur.description],'rows':cur.fetchall()};(out/(name+'.sql')).write_text(sql+'\n');(out/(name+'.json')).write_text(json.dumps(result,indent=2)+'\n');results[name]=result
manifest={'purpose':'Exploratory access-filter decision; neither interpretation applied by this script','snapshot':json.loads((parent/'manifest.json').read_text())['source_snapshot_id'],'source_run':parent.name,'code_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'scope':'DURF partners, 2021–2025; source Open access report','results':results};(out/'access_filter_review.py').write_bytes(Path(__file__).read_bytes());(out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps({'audit':str(out),'results':results},indent=2))
