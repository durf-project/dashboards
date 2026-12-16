"""Independent source-field audit for access categories and duplicate-report flags."""
from pathlib import Path
import sys,json,duckdb,hashlib
root=Path(__file__).resolve().parents[2];run=Path(json.loads((root/'data/requirements-v2/latest.json').read_text())['path']);m=json.loads((run/'manifest.json').read_text());c=duckdb.connect(m['parent_database'],read_only=True);out=run/'verification';refs=[]
partners=json.loads((root/'v2/partners.json').read_text());repos=[r for p in partners['partners'] for r in p['repositories']];quote=lambda s:"'"+s.replace("'","''")+"'"
for scope in ['all_sources','durf_partners']:
 for access in [[0,1,2,4,8],[1],[0],[1,8],[]]:
  name=scope+'-'+('_'.join(map(str,access)) or 'none');condition='year BETWEEN 2021 AND 2025'+(' AND repository IN ('+','.join(map(quote,repos))+')' if scope=='durf_partners' else '')
  codes=','.join(map(str,access)) or 'NULL'
  prefix='''WITH base AS (SELECT *,CASE access_raw WHEN 'http://purl.org/coar/access_right/c_abf2' THEN 1 WHEN 'http://purl.org/coar/access_right/c_16ec' THEN 2 WHEN 'http://purl.org/coar/access_right/c_f1cf' THEN 4 WHEN 'http://purl.org/coar/access_right/c_14cb' THEN 8 ELSE 0 END code,CASE WHEN repository IN ('pure.amsterdamumc.nl','research.vumc.nl') THEN 'amsterdamumc' ELSE repository END org FROM publication_memberships WHERE '''+condition+'''), selected AS (SELECT * FROM base WHERE publication_key IN (SELECT publication_key FROM base WHERE code IN ('''+codes+'''))), pairs AS (SELECT DISTINCT publication_key,code FROM selected WHERE code IN ('''+codes+''')), orgs AS (
 SELECT publication_key,org,COUNT(DISTINCT code) n_types,string_agg(DISTINCT CAST(code AS VARCHAR),',' ORDER BY CAST(code AS VARCHAR)) signature FROM selected WHERE code IN ('''+codes+''') GROUP BY publication_key,org), differences AS (SELECT publication_key,MAX(n_types)>1 within_flag,MIN(signature)<>MAX(signature) cross_flag FROM orgs GROUP BY publication_key), pubs AS (SELECT publication_key,bool_or(local_pdf) pdf FROM selected GROUP BY publication_key), sizes AS (SELECT publication_key,COUNT(*) n FROM pairs GROUP BY publication_key)'''
  queries={'overview':prefix+''' SELECT COUNT(DISTINCT p.publication_key),COUNT(DISTINCT p.publication_key) FILTER(WHERE p.pdf),COUNT(DISTINCT p.publication_key) FILTER(WHERE NOT p.pdf),(SELECT COUNT(*) FROM pairs),COUNT(DISTINCT p.publication_key) FILTER(WHERE s.n>1),COUNT(DISTINCT p.publication_key) FILTER(WHERE d.cross_flag),COUNT(DISTINCT p.publication_key) FILTER(WHERE d.within_flag) FROM pubs p JOIN sizes s USING(publication_key) JOIN differences d USING(publication_key);''','categories':prefix+' SELECT code,COUNT(DISTINCT publication_key) FROM pairs GROUP BY code ORDER BY code;'}
  results={}
  for key,sql in queries.items():
   (out/('source-access-'+name+'-'+key+'.sql')).write_text(sql+'\n');results[key]=[list(r) for r in c.execute(sql).fetchall()]
  refs.append({'scope':scope,'access':access,**results})
(out/'source-access-reference.json').write_text(json.dumps(refs,indent=2)+'\n');(out/'verify_source_access.py').write_bytes(Path(__file__).read_bytes());print(json.dumps({'source_access_cases':len(refs),'code_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}))
